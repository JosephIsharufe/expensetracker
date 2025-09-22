import os
import csv
import re
from datetime import datetime
from google import genai
import pandas as pd
import json
from dotenv import load_dotenv

load_dotenv()


key  = genai.Client(api_key =os.getenv('API_KEY'))
category_log= os.getenv('CATEGORY_LOG')
#transaction_file = get_tracker_filename()
tracker_dir = os.getenv('TRACKER_DIR')
category_file =  os.getenv('CATEGORY_FILE')
default_trackers = os.getenv('DEFAULT_TRACKER')



def get_default_trackers():
    """_summary_
     This function loads the default trackers from a JSON file.

    Returns:
         _dict: A dictionary of default trackers and their categories.
    """
    try:
        if os.path.exists(default_trackers):
            with open(default_trackers, "r") as file:
                categories = json.load(file)
                return categories
    except Exception:
        print('this function is not working')
        
def save_tracker_categories(file_name,categories):
    
    data={}
    try:
        if os.path.exists(category_file):
            with open(category_file,'r') as file:
                data = json.load(file)
    except Exception:
        pass
    data[file_name] = categories

    with open(category_file, "w") as f:
        json.dump(data, f, indent=4)

#def list_user_trackers(user_id):

def load_tracker_categories(file_name):
    if os.path.exists(category_file):
        with open(category_file,'r') as f:
            data = json.load(f)
            return data.get(file_name,[])
    return []


def create_tracker():
    if not os.path.exists(tracker_dir):
        os.makedirs(tracker_dir)

    default = get_default_trackers()
    print(default)
    print("\n what kind of expenses do you want to track?")
    print("choose from our available options or enter your own custom categories ")

    options = list(default.keys())+['Custom']
    for i, option in enumerate(options,1):
        print(f"{i}. {option}")

    choice = input("enter your choice(1-5 or name)").strip()

    if choice.isdigit():
        index = int(choice)-1
        if index < len(options):
            tracker_type = options[index]
        else:
            print("invalid option selected")
            return None,None
    else:
        tracker_type = choice

    name = input("Enter name for new tracker (e.g., 'Building Project'): ").strip().lower().replace(" ", "_")
    tracker_file = os.path.join(tracker_dir, f"{name}.csv")

    if tracker_type in default:
        categories = default[tracker_type]
        #print(categories)
    else:
        custom = input('Enter your custom categories(comma-separated): ')
        categories = [cat.strip().title() for cat in custom.split(',') if cat.strip()]
        categories = list(set(categories))  # remove duplicates
        tracker_type = tracker_type.replace(" ","_").lower()
    
    save_tracker_categories(f"{tracker_file}", categories)
   
    return tracker_file, categories

def get_tracker_filename():
    while True:
        print("\n--- Expense Tracker ---")
        print("1. Use an existing tracker")
        print("2. Create a new tracker")
        choice = input("Select an option (1 or 2): ")

        if choice == '1':
            files = []
            for f in os.listdir(tracker_dir):
                if f.endswith('.csv'):
                    if f != "category_log.csv":
                        files.append(f)
            if files:
                print("Existing trackers:")
                for i, file in enumerate(files, 1):
                    print(f"{i}. {file}")
            else:
                print("No existing trackers found. Please create a new one.")
                continue
           
            idx = int(input("Select a tracker by number: "))
            categories = load_tracker_categories(files[idx - 1])
            return files[idx - 1],categories

        elif choice == '2':
            return create_tracker()

        else:
            print("Invalid option. Try again.")

def predict_category(description,categories):

    prompt = f"""
    Here is a list of categories:
    {', '.join(categories)}

    Based on the description below, please pick the single best matching category:
    "{description}"

    Please respond with the category that best matches the description above.
    """
    response = key.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt,
    )
    return response.text.strip()

def convert_csv_to_excel(csv_file="Transaction.csv", excel_file="Transaction.xlsx"):
    
    if os.path.exists(csv_file):
        df = pd.read_csv(csv_file)
        df.to_excel(excel_file, index=False)


def initialize_tracker(transaction_file):
    """check if file already exists, if not create it"""
    print("Initializing tracker...")
    dir = os.path.join(tracker_dir, transaction_file)
    
    if not os.path.exists(dir):
        starting_balance = float(input("Enter starting balance: "))
        with open(transaction_file, 'w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['Date', 'Type', 'Description', 'Category', 'Amount', 'Balance'])
            writer.writerow([datetime.now().strftime('%Y-%m-%d'), 'Income', 'Initial Balance', 'Startup', starting_balance, starting_balance])

            print("Tracker initialized with starting balance of", starting_balance)
            return transaction_file
    
    else:
        print("Tracker already initialized.")
        print(get_balance(dir))


def get_balance(transaction_file):
    """Get the current balance from the transaction file."""
    
    if os.path.exists(transaction_file):
        with open(transaction_file, 'r') as file:
            reader = csv.reader(file)
            rows = list(reader)
            if rows:
                last_row = rows[-1]
                return float(last_row[5])
    return 0

def extract_amount(description):
    match = re.findall(r'\d+(?:,\d{3})*(?:\.\d+)?', description.replace(',', ''))
    if match:
        amounts = [float(amount) for amount in match]
        return(max(amounts) if len(amounts) > 1 else amounts[0])
    else:
        amounts= float(input('enter the amount: '))
        return amounts


def add_transaction(transaction_file,categories):
    print(transaction_file)
    
    """Add a transaction to the tracker."""
    transaction_type = input("Enter transaction type (Income/Expense): ").strip()
    transaction_type = transaction_type.capitalize()
    if transaction_type not in ['Income', 'Expense']:
        print("Invalid transaction type. Please enter 'Income' or 'Expense'.")
        return
    
    description = input("Enter description with amount (e.g., 'bought cement for 35000'): ").strip()
    amount =  extract_amount(description)
    if description == "":
        description = "None"
        predicted_category = "Personal"
    
   
    if transaction_type =='Income' :
        if amount < 0:
            print("Income amount cannot be negative.")
            return
        else:
            predicted_category = "New Income"
    else:
        predicted_category = predict_category(description, categories)
        print(f"Predicted category: {predicted_category}")

    dir = os.path.join(tracker_dir, transaction_file)
    current_balance = get_balance(dir)
    new_balance = current_balance + amount if transaction_type == 'Income' else current_balance - amount

    

    with open(dir,mode='a',newline="") as file:
        writer = csv.writer(file)
        writer.writerow([datetime.now().strftime('%Y-%m-%d'), transaction_type, description, predicted_category, amount, new_balance])

    with open(category_log, 'a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([description, predicted_category])

    print(f'{transaction_type} added succesfully')
    print(f"New balance: {new_balance}")
    convert_csv_to_excel()

def main():
    """Main function to run the tracker."""
    transaction_file, categories = get_tracker_filename()
    initialize_tracker(transaction_file)


    while True:
        user_input = input("Do you want to add a transaction? (y/n): ").lower()
        if user_input == 'y':
            add_transaction(transaction_file, categories)
        elif user_input == 'n':
            print("Goodbye!")
            break
        else:
            print("Invalid input. Please enter 'y' or 'n'.")


if __name__ == "__main__":
    main()