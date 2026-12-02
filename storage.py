"""storage.py - file handling for the Bar Operations and Inventory Management System.

Responsible for loading and saving all records in one JSON file (bar_data.json),
creating sample data on the first run, and recovering from a missing or
malformed data file.
"""
import json
import os

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bar_data.json")

# Tuple: the six table names never change, so an immutable tuple fits.
TABLE_NAMES = ("suppliers", "categories", "products",
               "employees", "customers", "transactions")


def default_data():
    """Return a fresh data set with a few sample records (no real personal data)."""
    data = {
        "suppliers": [
            {"supplier_id": 1, "supplier_name": "Cebu Beverage Supply", "phone": "032-123-4567",
             "email": "cebu_beverage@example.com", "address": "Cebu City"},
            {"supplier_id": 2, "supplier_name": "Visayas Food Trading", "phone": "032-234-5678",
             "email": "visayas_food@example.com", "address": "Mandaue City"},
        ],
        "categories": [
            {"category_id": 1, "category_name": "Beer", "description": "Alcoholic beer products"},
            {"category_id": 2, "category_name": "Bar Chow", "description": "Food and snack products"},
        ],
        "products": [
            {"product_id": 1, "supplier_id": 1, "category_id": 1, "product_name": "Red Horse Beer",
             "quantity_in_stock": 100, "price": 90.00},
            {"product_id": 2, "supplier_id": 1, "category_id": 1, "product_name": "San Miguel Pale Pilsen",
             "quantity_in_stock": 80, "price": 80.00},
            {"product_id": 3, "supplier_id": 2, "category_id": 2, "product_name": "Cheese Nachos",
             "quantity_in_stock": 30, "price": 180.00},
        ],
        "employees": [
            {"employee_id": 1, "first_name": "Carlo", "last_name": "Dela Cruz", "position": "Manager",
             "phone": "09170000001", "hire_date": "2026-06-01"},
            {"employee_id": 2, "first_name": "Ana", "last_name": "Reyes", "position": "Bartender",
             "phone": "09170000002", "hire_date": "2026-06-15"},
            {"employee_id": 3, "first_name": "Paolo", "last_name": "Garcia", "position": "Cashier",
             "phone": "09170000003", "hire_date": "2026-07-01"},
        ],
        "customers": [
            {"customer_id": 1, "first_name": "Mark", "last_name": "Santos",
             "phone": "09171234567", "email": "customer1@example.com"},
            {"customer_id": 2, "first_name": "Maria", "last_name": "Reyes",
             "phone": "09191234567", "email": "customer2@example.com"},
        ],
        "transactions": [
            {"transaction_id": 1, "customer_id": 1, "employee_id": 3, "product_id": 1,
             "quantity": 3, "transaction_date": "2026-10-01", "payment_method": "Cash"},
            {"transaction_id": 2, "customer_id": 1, "employee_id": 3, "product_id": 3,
             "quantity": 1, "transaction_date": "2026-10-01", "payment_method": "Cash"},
            {"transaction_id": 3, "customer_id": 2, "employee_id": 2, "product_id": 2,
             "quantity": 2, "transaction_date": "2026-10-01", "payment_method": "GCash"},
        ],
    }
    # Auto-increment counters (like AUTO_INCREMENT): an ID is never reused after a delete.
    data["counters"] = {name: len(data[name]) + 1 for name in TABLE_NAMES}
    return data


def is_valid_structure(data):
    """Raise ValueError if the loaded JSON does not look like our data file."""
    if not isinstance(data, dict):
        raise ValueError("top level is not a dictionary")
    for name in TABLE_NAMES:
        if not isinstance(data.get(name), list):
            raise ValueError(f"table '{name}' is missing or not a list")
    counters = data.get("counters")
    if not isinstance(counters, dict) or any(
            not isinstance(counters.get(name), int) for name in TABLE_NAMES):
        raise ValueError("counters are missing or invalid")


def save_data(data, path=DATA_FILE):
    """Write all records to disk. Mode 'w' replaces the old file with the new contents."""
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def load_data(path=DATA_FILE):
    """Load records from disk; create or repair the file when needed."""
    if not os.path.exists(path):
        print("No data file found. Creating a new one with sample records.")
        data = default_data()
        save_data(data, path)
        return data
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
        is_valid_structure(data)
        return data
    except ValueError as error:  # json.JSONDecodeError is a subclass of ValueError
        backup = path + ".bak"
        os.replace(path, backup)
        print(f"Data file is damaged ({error}).")
        print(f"The old file was kept as '{os.path.basename(backup)}'. Starting with sample records.")
        data = default_data()
        save_data(data, path)
        return data


def next_id(data, table):
    """Return the next unused ID for a table and advance its counter."""
    new_id = data["counters"][table]
    data["counters"][table] += 1
    return new_id
