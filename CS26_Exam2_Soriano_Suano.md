# CS 26 Exam 2 – Technical Documentation
## LeMarcs Bar Management System

**Authors:** Marc F. Soriano and Allen Dave L. Suano
**Course:** CS 26 – Software Development Fundamentals, University of Mindanao – College of Computing Education
**Language / version tested:** Python 3.13

---

## A. Program title and overview

**Program name:** LeMarcs Bar Management System

**Intended users:** A bar manager, cashier, or staff member who needs a simple way to keep track of suppliers, products, employees, customers, and sales without a spreadsheet or a database server.

This program is a menu-driven, text-based Python application for a small bar. It keeps records for suppliers, categories, products, employees, customers, and transactions in Python lists of dictionaries, then saves them in a JSON file. The user can create, view, update, and delete records in each table. The program also checks the input, prevents some invalid deletions, computes sales totals, and saves changes between runs.

---

## B. Problem description

A bar handles many connected pieces of information every day: which supplier provides which product, how much stock is left, who processed a sale, and who bought what. When this is written on paper or in a loose notebook, records are easily lost, duplicated, or entered with mistakes (for example, a sale recorded for a product that does not exist, or a negative quantity).

The program was made to keep these records organized, check the values entered by the user, prevent deletion of records that are still being used, and save the data so it is still available after closing the program.

| Stage | Description |
|---|---|
| **Inputs** | Menu choices, record IDs, and field values typed by the user (names, phone, email, quantity, price, dates, payment method) |
| **Processing** | Validates each value, converts it to the right type (`int`, `float`, `str`), checks that referenced IDs exist, checks for duplicates, computes transaction totals, and checks whether a record is still in use before deleting |
| **Outputs** | Formatted text tables of records, confirmation or error messages, a sales summary, and the updated `bar_data.json` file |

---

## C. Program objectives

1. **Create** a new record in any of the six tables (suppliers, categories, products, employees, customers, transactions) and save it to a file.
2. **Read** all records of a table, or one record by its ID, in an aligned text table.
3. **Update** an existing record while keeping unchanged fields when the user presses Enter.
4. **Delete** a record only when no other record depends on it (e.g., a supplier with products cannot be deleted).
5. **Calculate** each transaction's total (`quantity × product price`) and the overall sales total, and **reject invalid input** (wrong type, out of range, non-existent ID, bad date) without crashing.

---

## D. Program requirements and features

### Implemented features

| Feature | Description |
|---|---|
| Six-table CRUD | Create, Read all, Read one by ID, Update, Delete for every table |
| Field validation | Text length, phone format, email format, whole numbers, positive prices, real calendar dates |
| Foreign-key checking | A product must use an existing supplier and category; a transaction must use an existing customer, employee, and product |
| Unique category name | Two categories cannot share the same name (case-insensitive) |
| Safe delete | A record that is still referenced by another table cannot be deleted; delete asks for `y/n` confirmation |
| Auto-increment IDs | Each table has a counter; an ID is never reused after a delete |
| Transaction totals | The total of each sale and the overall sales summary |
| Persistence | Data is saved to `bar_data.json` after every create, update, or delete |
| File recovery | A missing file is recreated with sample data; a damaged file is backed up and replaced |

### Assumptions and limitations

- One user at a time; the program has no login.
- Each transaction contains **one product** (a deliberate simplification).
- A transaction total uses the product's **current** price, so changing a product's price also changes the computed totals of its earlier transactions.
- Optional fields (email, description) can be changed to another value but cannot be cleared once filled in.
- Creating a transaction does **not** reduce `quantity_in_stock`.
- Sample data uses fictional names and `example.com` e-mail addresses only.

### Planned enhancements (not implemented)

- Automatically deduct stock when a sale is recorded and warn when stock is low.
- Search by name and sort/filter records.
- Multi-item transactions (a separate order-line table).
- Replace the text menus with a Tkinter window, using the same CRUD functions underneath.
- Replace the JSON file with an SQLite database, so foreign keys, unique constraints and queries are handled by the database instead of Python code.

---

## E. Program structure and modules

```text
bar_inventory/
├── bar_inventory.py     # main program: menus, validation, CRUD operations
├── storage.py           # file handling: load / save / sample data / recovery
└── bar_data.json        # data file (created automatically on the first run)
```

| File | Purpose |
|---|---|
| `bar_inventory.py` | Entry point. Holds the table definitions, input validation, the CRUD functions, the report, and the menus. Run with `python bar_inventory.py`. |
| `storage.py` | All file operations. Loads and saves the JSON file, creates sample records, repairs a damaged file, and hands out new IDs. |
| `bar_data.json` | Generated data file. It is not source code and is recreated if deleted. |

**How the modules work together:** `bar_inventory.py` begins with `import storage`. `main()` calls `storage.load_data()` once at start-up to get the data dictionary. Every CRUD function that changes data calls `storage.save_data(data)` afterwards, and `create_record()` calls `storage.next_id()` to obtain a new ID. The `storage` module does not know anything about menus, which keeps file handling separate from the user interface.

```python
import storage            # at the top of bar_inventory.py

def main():
    data = storage.load_data()     # read (or create) the data file
    ...
```

---

## F. Data structures

### List – the records of each table

Each table is a **list of dictionaries**. A list is ordered, can grow and shrink, and is easy to loop through, which matches a table whose rows are added and deleted at any time.

```python
data["suppliers"] = [
    {"supplier_id": 1, "supplier_name": "Cebu Beverage Supply", "phone": "032-123-4567",
     "email": "cebu_beverage@example.com", "address": "Cebu City"},
    {"supplier_id": 2, "supplier_name": "Visayas Food Trading", ...},
]
data["suppliers"].append(record)     # Create
data["suppliers"].remove(record)     # Delete
```

### Tuple – fixed field definitions and table names

A tuple is immutable, so it is ideal for information that must **not** change while the program runs: the list of table names and the definition of each field.

```python
TABLE_NAMES = ("suppliers", "categories", "products", "employees", "customers", "transactions")

# each field: (key, prompt label, data kind, required?)
("quantity", "Quantity", "int_pos", True)
```

### Dictionary – one record, plus the table definitions and counters

A dictionary stores data as **key → value** pairs, so a record can be read by field name (`record["price"]`) instead of by position. Dictionaries are also used for the table configuration (`TABLES`) and the auto-increment counters.

```python
record = {"product_id": 1, "supplier_id": 1, "category_id": 1,
          "product_name": "Red Horse Beer", "quantity_in_stock": 100, "price": 90.0}

data["counters"] = {"suppliers": 3, "categories": 3, "products": 4, ...}   # next free ID per table
```

---

## G. Functions

### `bar_inventory.py`

| Function | Parameters | Returns | Purpose |
|---|---|---|---|
| `find_record` | `data, table, record_id` | record dict or `None` | Look up one record by its ID |
| `validate` | `kind, raw, data` | converted value | Check and convert one typed value; raises `ValueError` with a message if invalid |
| `read_value` | `label, kind, required, data, current=None, default=None` | valid value | Ask repeatedly until the input is valid; Enter keeps the current value |
| `is_duplicate` | `data, table, key, value, ignore_id=None` | `bool` | Detect a repeated unique value (category name) |
| `collect_fields` | `data, table, existing=None` | dict of values | Ask for every field of a table (used by create and update) |
| `transaction_total` | `data, record` | `float` | Quantity × product price |
| `print_rows` | `data, table, rows` | nothing | Print records as an aligned table |
| `ask_id` | `data, table, action` | record or `None` | Ask for an ID and find the record |
| `create_record` | `data, table` | nothing | **C**reate: add and save a record |
| `read_records` / `search_record` | `data, table` | nothing | **R**ead: list all or find one by ID |
| `update_record` | `data, table` | nothing | **U**pdate: edit a record and save |
| `find_dependents` | `data, table, record_id` | list of `(child_table, count)` | Find records that still use this record |
| `delete_record` | `data, table` | nothing | **D**elete: block, confirm, remove, save |
| `sales_summary` | `data` | nothing | Count transactions and total sales |
| `table_menu` / `main` | `data[, table]` | nothing | Menus and the main program loop |

### `storage.py`

| Function | Parameters | Returns | Purpose |
|---|---|---|---|
| `default_data` | none | dict | Build sample records and counters |
| `is_valid_structure` | `data` | nothing (raises `ValueError`) | Check that a loaded file has all six tables and counters |
| `load_data` | `path=DATA_FILE` | dict | Read the file, or create/repair it |
| `save_data` | `data, path=DATA_FILE` | nothing | Write all records to the file |
| `next_id` | `data, table` | `int` | Return the next ID and advance the counter |

### Code excerpt 1 – reusable CRUD with one function for all tables

```python
def create_record(data, table):
    values = collect_fields(data, table)                        # 1. ask + validate every field
    record = {TABLES[table]["id"]: storage.next_id(data, table)}  # 2. new auto-increment ID
    record.update(values)                                       # 3. add the field values
    data[table].append(record)                                  # 4. add to the list in memory
    storage.save_data(data)                                     # 5. write to the file
```

The function can be used for all six tables because the table name is passed as a parameter and the field definitions are stored in `TABLES`. This reduced repetition in the code. After a record is added, the program immediately saves the updated data to the JSON file.

### Code excerpt 2 – protecting related data when deleting

```python
def find_dependents(data, table, record_id):
    found = []
    for child, field, parent in REFERENCES:
        if parent == table:
            count = sum(1 for row in data[child] if row[field] == record_id)
            if count:
                found.append((child, count))
    return found
```

`REFERENCES` stores the relationships between tables as `(child table, foreign-key field, parent table)` entries. Before deleting a record, the program checks whether another record still refers to it. For example, it will not delete a supplier while products still use that supplier.

---

## H. File handling

| Item | Detail |
|---|---|
| File name / format | `bar_data.json` – JSON text containing the six tables and the ID counters |
| Location | Same folder as the program files |
| Reading | `open(path, "r", encoding="utf-8")` with `json.load()` |
| Writing | `open(path, "w", encoding="utf-8")` with `json.dump(data, file, indent=2)` |
| Mode `"w"` | Replaces the whole file with the current in-memory data. Mode `"a"` (append) is not used because JSON must stay one valid document. |

```python
def save_data(data, path=DATA_FILE):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
```

**Role of `with open(...)`:** it closes the file automatically when the block ends, even if an error occurs, so data is flushed to disk and the file is not left locked.

**Absent file:** `load_data()` checks `os.path.exists()`. If the file is missing (first run), it creates it from `default_data()` and prints a message.

**Malformed file:** If the JSON cannot be parsed, or it is missing a table or counters, `load_data()` catches the `ValueError`, renames the damaged file to `bar_data.json.bak`, creates a fresh file with sample data, and tells the user. The user's old data is kept in the backup rather than destroyed.

**Persistence:** Yes. Records persist between runs because every create, update, and delete calls `save_data()` (see test T8).

---

## I. Error handling

### Input-validation errors (expected, caused by the user)

`validate()` raises `ValueError` with a clear message, and `read_value()` catches it and asks again. These are *expected* problems, so the program continues normally.

```python
try:
    return validate(kind, raw, data)
except ValueError as error:
    print(f"  Invalid: {error}")      # then the while-loop asks again
```

| Expected error | Handling |
|---|---|
| Text instead of a number (`abc`) | `int()` / `float()` raises `ValueError` → "Enter a whole number." |
| Quantity of 0 or less, price of 0 or less | Range check → "Value must be at least 1." |
| Impossible date (`2026-13-45`) | `datetime.strptime()` raises `ValueError` → asks again |
| Non-existent foreign key (product 999) | `find_record()` returns `None` → "No product with ID 999 exists." |
| Bad phone / email format | Regular-expression check |
| Blank required field | "this field is required." |
| Duplicate category name | `is_duplicate()` → asks again |
| Invalid menu choice | Message, menu shown again |
| Record ID not found | "No … with ID … was found." |

### Environment and unexpected errors

```python
if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):      # Ctrl+C / Ctrl+D
        print("\nProgram closed by the user.")
    except OSError as error:                   # e.g., cannot write the file
        print(f"\nFile error: {error}")
    except Exception as error:                 # a bug in our code
        print(f"\nUnexpected error: {type(error).__name__}: {error}")
```

These are not caused by typing a wrong value. `KeyboardInterrupt`/`EOFError` mean the user closed the input, `OSError` means the disk or folder cannot be written, and the final `except Exception` is a safety net for programming errors so the user sees a short message instead of a raw traceback. The specific exceptions are listed first, and the broad `Exception` is last so it does not hide them.

---

## J. Testing, debugging, and results

**Test method:** Each test started from a fresh copy of the program folder (no `bar_data.json`, so sample data was created). Inputs were entered one line at a time in the order shown, the console output was read, and `bar_data.json` was opened afterward to confirm what was saved. Tested with Python 3.13.

| Test ID | Scenario | Input | Expected result | Actual result | Status |
|---|---|---|---|---|---|
| T1 | **Normal** – create a supplier | Menu `1` → `1`; name `Manila Spirits Co`, phone `0917 555 0100`, email `manila@example.com`, address `Manila` | Record saved with the next ID (3) | `Saved. New supplier ID: 3`; the supplier appears in `bar_data.json` | Pass |
| T2 | **Boundary** – lowest allowed stock and price | Create product: supplier `1`, category `1`, name `Test Peanuts`, stock `0`, price `0.01` | Accepted (0 stock and 0.01 price are the minimum valid values) | `Saved. New product ID: 4`; stored as `quantity_in_stock: 0`, `price: 0.01` | Pass |
| T3 | **Invalid** – bad transaction values | Create transaction: product `999`, then `1`; quantity `abc`, `0`, `-2`, then `2`; date `2026-13-45`, then `2026-11-16`; payment `Cash` | Each bad value rejected with a message, then the valid values accepted | Messages shown: "No product with ID 999 exists.", "Enter a whole number.", "Value must be at least 1." (twice), "Use the format YYYY-MM-DD…". Then `Saved. New transaction ID: 4` with quantity 2 | Pass |
| T4 | **Read** – all, one, and missing | Products → `2`; then `3` with ID `1`; then `3` with ID `77` | Table of 3 products; product 1 shown; "not found" for 77 | 3-row table printed; Red Horse Beer row shown; `No product with ID 77 was found.` | Pass |
| T5 | **Update** – change one field | Products → `4`, ID `1`; Enter to keep the first four fields; price `95.5` | Only the price changes | `Record updated and saved.`; file shows price `95.5`, all other fields unchanged | Pass |
| T6 | **Invalid/failure** – delete a record in use | Suppliers → `5`, ID `1` | Delete refused because products use this supplier | `Cannot delete: this record is still used by 2 products.`; supplier 1 still in the file | Pass |
| T7 | **Delete** – cancel, then confirm | Add category `Cocktails`; Categories → `5`, ID `3`, answer `n`; again, answer `y` | First attempt cancelled; second removes the record | `Delete cancelled.`, then `Record deleted and saved.`; categories left: Beer, Bar Chow; counter stays at 4 (ID 3 not reused) | Pass |
| T8 | **Persistence** – restart the program | Run T1, exit, start again; Suppliers → `2` | `Manila Spirits Co` still listed | 3 suppliers listed, including `Manila Spirits Co` | Pass |
| T9 | **Missing file** – first run | No `bar_data.json`; start program, menu `7` | File created with sample data; summary computed | `No data file found. Creating a new one…`; summary: 3 transactions, total `610.00` (270 + 180 + 160) | Pass |
| T10 | **Malformed file** | `bar_data.json` contains `{"suppliers": [ broken`; start program | Program does not crash; old file kept; sample data loaded | `Data file is damaged (Expecting value…)`; folder then contains `bar_data.json` and `bar_data.json.bak`; menu appears | Pass |
| T11 | **Invalid** – duplicate category | Categories → `1`, name `beer` (existing `Beer`), then `Cocktails` | Duplicate rejected (case-insensitive), then unique name accepted | `Invalid: that category name already exists.`, then `Saved. New category ID: 3` | Pass |
| T12 | **Invalid** – phone, e-mail, required field | Create supplier: phone `ABC`, `12`, then `0917 000 0000`; e-mail `bad@`, then `good@example.com`; blank address twice, then `Davao` | Each invalid value rejected | Phone rejected twice, e-mail rejected, "this field is required." shown twice; supplier saved as ID 3 | Pass |
| T13 | **Failure** – input stream ends / invalid menu | Type `9` at the main menu; later, end input (Ctrl+D) inside a sub-menu | "Invalid choice" message; clean exit without traceback | `Invalid choice. Please enter 0-7.`; `Program closed by the user.` | Pass |

### Debugging observation

**What we observed:** While running test T5 (update), the prompt for the price showed Python's default float format:

```text
Price per unit [90.0]:
```

Everywhere else the price is displayed as `90.00`, so the update prompt was inconsistent and confusing for money values. The data was stored correctly; only the display was wrong.

**Cause:** `read_value()` built the hint with `f" [{current}]"`, which prints a float using its default representation.

**Correction:** A separate case was added for the `"money"` data kind so the current value is formatted with two decimals.

```python
if current is None:
    hint = ""
elif kind == "money":
    hint = f" [{current:.2f}]"   # show 90.00 instead of Python's default 90.0
else:
    hint = f" [{current}]"
```

**Verification:** The update test (T5) was repeated after the change. The prompt now shows `Price per unit [90.00]:`, and after entering `95.5` the file still contains `"price": 95.5`, with the other fields unchanged. Update tests on the transaction table were also repeated to confirm that the other prompts did not change.

**Another issue checked while testing:** For the price check we used `math.isfinite()` in addition to `amount <= 0`, because Python accepts `float("nan")` and `float("inf")` and a NaN would pass a simple `<= 0` comparison. We verified this by calling `validate("money", value, {})` directly: `nan`, `inf`, `-5`, and `0` were all rejected with "Price must be greater than 0.", while `0.01` and `90` were accepted (returned `0.01` and `90.0`).

---

## K. Conclusion

The program meets its main purpose: it manages six related tables, supports create, read, update, and delete operations, checks most user input, prevents deletion of records that are still referenced, computes transaction and sales totals, and saves data in a JSON file. Separating file handling in `storage.py` from the menus and record operations in `bar_inventory.py` made the program easier to organize and test.

**Limitations:** one product per transaction, no automatic stock deduction, totals depend on the current product price, only one user, no search, and optional fields cannot be cleared.

**Possible improvements:**
1. Deduct stock automatically when a sale is recorded and warn about low stock.
2. Store the unit price inside each transaction (price at the time of sale) and add search/sort by name or date.

---

## L. References

- Python Software Foundation. *Python 3 documentation*: built-in types, functions, file input/output, `json`, exceptions, and `datetime`. https://docs.python.org/3/
- Python Software Foundation. *The Python Tutorial*: https://docs.python.org/3/tutorial/
- Course materials and class discussions in CS 26 – Software Development Fundamentals were used to guide the program design, testing approach, and documentation format.
- Bro Code (YouTube channel). Python programming tutorials – the main learning reference for the Python fundamentals used in this program (variables, lists, tuples, dictionaries, functions, loops, file handling, exceptions, and modules).

- **Acknowledgment of assistance:** Claude (Anthropic) and Perplexity were used to refine the draft of this document and to assist in coding. Used for reviewing and debugging the program along its development.

**Development notes:** The program and documentation were developed by Marc F. Soriano . We tested the application manually using the scenarios listed in Section J and revised the documentation after reviewing the program’s behavior and test results.
