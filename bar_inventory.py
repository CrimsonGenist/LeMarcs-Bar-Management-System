"""LeMarcs Bar Management System

Basic CRUD (Create, Read, Update, Delete) for six tables:
suppliers, categories, products, employees, customers, transactions.
Records are kept in memory (lists of dictionaries) and saved to bar_data.json
through the storage module.
"""
import math
import re
from datetime import date, datetime

import storage

# ---------------------------------------------------------------------------
# Table definitions
# Each field is a tuple: (key, prompt label, data kind, required?)
# "fk:<table>" means the value must be an existing ID in that table.
# ---------------------------------------------------------------------------
TABLES = {
    "suppliers": {
        "title": "Supplier", "id": "supplier_id", "unique": (),
        "fields": (("supplier_name", "Supplier name", "text", True),
                   ("phone", "Phone", "phone", True),
                   ("email", "Email (optional)", "email", False),
                   ("address", "Address", "text", True)),
    },
    "categories": {
        "title": "Category", "id": "category_id", "unique": ("category_name",),
        "fields": (("category_name", "Category name", "text", True),
                   ("description", "Description (optional)", "text", False)),
    },
    "products": {
        "title": "Product", "id": "product_id", "unique": (),
        "fields": (("supplier_id", "Supplier ID", "fk:suppliers", True),
                   ("category_id", "Category ID", "fk:categories", True),
                   ("product_name", "Product name", "text", True),
                   ("quantity_in_stock", "Quantity in stock", "int_nonneg", False),
                   ("price", "Price per unit", "money", True)),
    },
    "employees": {
        "title": "Employee", "id": "employee_id", "unique": (),
        "fields": (("first_name", "First name", "text", True),
                   ("last_name", "Last name", "text", True),
                   ("position", "Position", "text", True),
                   ("phone", "Phone", "phone", True),
                   ("hire_date", "Hire date (YYYY-MM-DD)", "date", True)),
    },
    "customers": {
        "title": "Customer", "id": "customer_id", "unique": (),
        "fields": (("first_name", "First name", "text", True),
                   ("last_name", "Last name", "text", True),
                   ("phone", "Phone", "phone", True),
                   ("email", "Email (optional)", "email", False)),
    },
    "transactions": {
        "title": "Transaction", "id": "transaction_id", "unique": (),
        "fields": (("customer_id", "Customer ID", "fk:customers", True),
                   ("employee_id", "Employee ID", "fk:employees", True),
                   ("product_id", "Product ID", "fk:products", True),
                   ("quantity", "Quantity", "int_pos", True),
                   ("transaction_date", "Date (YYYY-MM-DD)", "date", False),
                   ("payment_method", "Payment method (Cash/GCash/...)", "text", True)),
    },
}

# (child table, foreign-key field, parent table): used to block unsafe deletes.
REFERENCES = (("products", "supplier_id", "suppliers"),
              ("products", "category_id", "categories"),
              ("transactions", "customer_id", "customers"),
              ("transactions", "employee_id", "employees"),
              ("transactions", "product_id", "products"))

MENU_ORDER = ("suppliers", "categories", "products", "employees", "customers", "transactions")


# ---------------------------------------------------------------------------
# Validation (input-validation errors are raised as ValueError with a message)
# ---------------------------------------------------------------------------
def find_record(data, table, record_id):
    """Return the record dictionary with this ID, or None if it does not exist."""
    id_key = TABLES[table]["id"]
    for record in data[table]:
        if record[id_key] == record_id:
            return record
    return None


def validate(kind, raw, data):
    """Convert one typed string to the right Python type or raise ValueError."""
    if kind == "text":
        if len(raw) > 100:
            raise ValueError("Maximum of 100 characters.")
        return raw
    if kind == "phone":
        if not re.fullmatch(r"[0-9+\- ]{7,20}", raw):
            raise ValueError("Phone must be 7-20 characters (digits, +, - or spaces).")
        return raw
    if kind == "email":
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", raw):
            raise ValueError("Enter a valid email such as name@example.com.")
        return raw
    if kind in ("int_pos", "int_nonneg"):
        try:
            number = int(raw)
        except ValueError:
            raise ValueError("Enter a whole number.") from None
        minimum = 1 if kind == "int_pos" else 0
        if number < minimum:
            raise ValueError(f"Value must be at least {minimum}.")
        return number
    if kind == "money":
        try:
            amount = float(raw)
        except ValueError:
            raise ValueError("Enter a number such as 90 or 90.50.") from None
        if not math.isfinite(amount) or amount <= 0:
            raise ValueError("Price must be greater than 0.")
        return round(amount, 2)
    if kind == "date":
        try:
            datetime.strptime(raw, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Use the format YYYY-MM-DD (a real calendar date).") from None
        return raw
    if kind.startswith("fk:"):
        parent = kind[3:]
        try:
            parent_id = int(raw)
        except ValueError:
            raise ValueError("Enter an ID number.") from None
        if find_record(data, parent, parent_id) is None:
            raise ValueError(f"No {TABLES[parent]['title'].lower()} with ID {parent_id} exists.")
        return parent_id
    raise ValueError(f"Unknown field type '{kind}'.")  # programming mistake, not user input


def read_value(label, kind, required, data, current=None, default=None):
    """Keep asking until the user gives a valid value (Enter keeps/defaults when allowed)."""
    while True:
        if current is None:
            hint = ""
        elif kind == "money":
            hint = f" [{current:.2f}]"  # show 90.00 instead of Python's default 90.0
        else:
            hint = f" [{current}]"
        raw = input(f"  {label}{hint}: ").strip()
        if raw == "":
            if current is not None:
                return current
            if kind == "date" and not required:
                return str(date.today())
            if default is not None:
                return default
            if kind == "int_nonneg" and not required:
                return 0
            if not required:
                return ""
            print("  Invalid: this field is required.")
            continue
        try:
            return validate(kind, raw, data)
        except ValueError as error:
            print(f"  Invalid: {error}")


def is_duplicate(data, table, key, value, ignore_id=None):
    """True if another record in the table already has this value (case-insensitive)."""
    id_key = TABLES[table]["id"]
    for record in data[table]:
        if record[id_key] != ignore_id and str(record[key]).lower() == str(value).lower():
            return True
    return False


def collect_fields(data, table, existing=None):
    """Ask for every field of a table. If 'existing' is given, Enter keeps the old value."""
    spec = TABLES[table]
    values = {}
    for key, label, kind, required in spec["fields"]:
        current = existing[key] if existing else None
        if current == "":
            current = None  # empty optional field: nothing to show as the current value
        while True:
            value = read_value(label, kind, required, data, current)
            ignore = existing[spec["id"]] if existing else None
            if key in spec["unique"] and is_duplicate(data, table, key, value, ignore):
                print(f"  Invalid: that {label.lower()} already exists.")
                continue
            break
        values[key] = value
    return values


# ---------------------------------------------------------------------------
# Display helpers
# ---------------------------------------------------------------------------
def transaction_total(data, record):
    """Total = quantity x the product's current price."""
    product = find_record(data, "products", record["product_id"])
    return record["quantity"] * product["price"] if product else 0.0


def print_rows(data, table, rows):
    """Print records as an aligned text table."""
    if not rows:
        print("  (no records)")
        return
    columns = [TABLES[table]["id"]] + [field[0] for field in TABLES[table]["fields"]]
    if table == "transactions":
        columns.append("total")
    grid = []
    for row in rows:
        line = []
        for column in columns:
            if column == "total":
                value = f"{transaction_total(data, row):.2f}"
            elif column == "price":
                value = f"{row[column]:.2f}"
            else:
                value = str(row[column])
            line.append(value)
        grid.append(line)
    widths = [max(len(columns[i]), *(len(line[i]) for line in grid)) for i in range(len(columns))]
    print("  " + " | ".join(columns[i].ljust(widths[i]) for i in range(len(columns))))
    print("  " + "-+-".join("-" * width for width in widths))
    for line in grid:
        print("  " + " | ".join(line[i].ljust(widths[i]) for i in range(len(columns))))
    print(f"  ({len(rows)} record{'s' if len(rows) != 1 else ''})")


def ask_id(data, table, action):
    """Ask for a record ID and return the matching record, or None."""
    raw = input(f"  Enter the {TABLES[table]['title'].lower()} ID to {action}: ").strip()
    try:
        record_id = int(raw)
    except ValueError:
        print("  Invalid: the ID must be a whole number.")
        return None
    record = find_record(data, table, record_id)
    if record is None:
        print(f"  No {TABLES[table]['title'].lower()} with ID {record_id} was found.")
    return record


# ---------------------------------------------------------------------------
# CRUD operations
# ---------------------------------------------------------------------------
def create_record(data, table):
    """CREATE: collect valid values, add a new record, save to file."""
    print(f"\n-- Add {TABLES[table]['title']} --")
    values = collect_fields(data, table)
    record = {TABLES[table]["id"]: storage.next_id(data, table)}
    record.update(values)
    data[table].append(record)
    storage.save_data(data)
    print(f"  Saved. New {TABLES[table]['title'].lower()} ID: {record[TABLES[table]['id']]}")


def read_records(data, table):
    """READ: list every record in the table."""
    print(f"\n-- All {TABLES[table]['title']} records --")
    print_rows(data, table, data[table])


def search_record(data, table):
    """READ: show one record by ID."""
    print(f"\n-- Find {TABLES[table]['title']} by ID --")
    record = ask_id(data, table, "view")
    if record:
        print_rows(data, table, [record])


def update_record(data, table):
    """UPDATE: show the record, re-ask each field (Enter keeps the old value), save."""
    print(f"\n-- Update {TABLES[table]['title']} --")
    record = ask_id(data, table, "update")
    if record is None:
        return
    print("  Press Enter to keep the value shown in [brackets].")
    record.update(collect_fields(data, table, existing=record))
    storage.save_data(data)
    print("  Record updated and saved.")


def find_dependents(data, table, record_id):
    """Return [(child_table, count)] for records that still point to this record."""
    found = []
    for child, field, parent in REFERENCES:
        if parent == table:
            count = sum(1 for row in data[child] if row[field] == record_id)
            if count:
                found.append((child, count))
    return found


def delete_record(data, table):
    """DELETE: refuse if the record is still in use; otherwise confirm, remove, save."""
    print(f"\n-- Delete {TABLES[table]['title']} --")
    record = ask_id(data, table, "delete")
    if record is None:
        return
    record_id = record[TABLES[table]["id"]]
    dependents = find_dependents(data, table, record_id)
    if dependents:
        used_by = ", ".join(f"{count} {child}" for child, count in dependents)
        print(f"  Cannot delete: this record is still used by {used_by}.")
        print("  Delete or change those records first.")
        return
    print_rows(data, table, [record])
    if input("  Delete this record? (y/n): ").strip().lower() != "y":
        print("  Delete cancelled.")
        return
    data[table].remove(record)
    storage.save_data(data)
    print("  Record deleted and saved.")


def sales_summary(data):
    """Simple report: number of transactions and total sales value."""
    total = sum(transaction_total(data, row) for row in data["transactions"])
    print("\n-- Sales Summary --")
    print(f"  Transactions recorded : {len(data['transactions'])}")
    print(f"  Total sales value     : {total:,.2f}")


# ---------------------------------------------------------------------------
# Menus
# ---------------------------------------------------------------------------
def table_menu(data, table):
    """Sub-menu with the four CRUD actions for one table."""
    actions = {"1": create_record, "2": read_records, "3": search_record,
               "4": update_record, "5": delete_record}
    while True:
        print(f"\n=== {TABLES[table]['title'].upper()} MENU ===")
        print("1. Create (add)   2. Read all   3. Read one by ID")
        print("4. Update         5. Delete     0. Back")
        choice = input("Choose: ").strip()
        if choice == "0":
            return
        if choice in actions:
            actions[choice](data, table)
        else:
            print("Invalid choice. Please enter 0-5.")


def main():
    data = storage.load_data()
    while True:
        print("\n===== BAR OPERATIONS AND INVENTORY MANAGEMENT SYSTEM =====")
        for number, table in enumerate(MENU_ORDER, start=1):
            print(f"{number}. {TABLES[table]['title']}s" if table != "categories" else f"{number}. Categories")
        print("7. Sales summary")
        print("0. Exit")
        choice = input("Choose: ").strip()
        if choice == "0":
            print("Goodbye! All changes are already saved to bar_data.json.")
            break
        if choice.isdigit() and 1 <= int(choice) <= 6:
            table_menu(data, MENU_ORDER[int(choice) - 1])
        elif choice == "7":
            sales_summary(data)
        else:
            print("Invalid choice. Please enter 0-7.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram closed by the user.")
    except OSError as error:  # e.g. disk full / read-only folder when saving
        print(f"\nFile error: {error}")
    except Exception as error:  # unexpected programming error: report instead of a raw traceback
        print(f"\nUnexpected error: {type(error).__name__}: {error}")
