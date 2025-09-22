
# Expense Tracker with Google GenAI Categorization

## Overview

This project is an intelligent expense and income tracker that supports both single and multiple projects. It leverages Google GenAI to automatically categorize transactions based on user descriptions and allows seamless conversion of transaction logs from CSV to Excel format for better visualization.

---

## Features

- Create or select an existing tracker for expense/income logging.
- Use natural language descriptions for transactions.
- Automatically categorize transactions using Google GenAI.
- Maintain real-time balance tracking.
- Log category predictions for auditing or future improvements.
- Export transactions to Excel from CSV for better analysis.

---

## Dependencies

- `os`
- `csv`
- `re`
- `datetime`
- `google.genai` (Google GenAI client)
- `pandas`

Ensure all dependencies are installed before running the script.

---

## Key Components

### 1. Tracker Initialization
**Function:** `get_tracker_filename()`  
Prompts the user to select an existing CSV tracker or create a new one. Ensures structured naming conventions by formatting the filename.

**Function:** `initialize_tracker(transaction_file)`  
Creates a new tracker file if it doesn't already exist. Initializes it with a starting balance.

---

### 2. Transaction Handling
**Function:** `add_transaction()`  
Handles user input for new transactions, predicts the category, calculates updated balance, and appends data to the CSV tracker and category log.

**Function:** `extract_amount(description)`  
Extracts numerical amount(s) from user-provided description using regex. Prompts manually if no amount is found.

**Function:** `get_balance()`  
Retrieves the last recorded balance from the transaction file.

---

### 3. Category Prediction
**Function:** `get_category(description, categories)`  
Uses Google GenAI (`gemini-2.0-flash`) to predict the most appropriate category from a predefined list based on the transaction description.

**Predefined Categories:**
- Food & Water
- Material
- Transport
- Worker Payment
- Personal
- New Income

---

### 4. Data Export
**Function:** `convert_csv_to_excel()`  
Automatically converts the transaction CSV file into an Excel file for better visualization.

---

## Usage

1. Run the script.
2. Select or create a tracker.
3. Initialize with a starting balance (if new).
4. Continuously add transactions as needed.
5. Exit when done.

The tracker maintains real-time balance, logs all transactions, and stores predicted categories separately.

---

## Notes

- Ensure you provide valid Google API credentials before using GenAI.
- Use clear, descriptive transaction inputs to get accurate category predictions.
- Excel exports will be automatically updated after each transaction.

---

## Author
Isharufe Joseph