# CS 26 Exam 3 – Technical Documentation
## LeMarcs Bar Management System

**Authors:** Marc F. Soriano and Allen Dave L. Suano
**Course / Section:** CS 26 – Software Development Fundamentals / [SECTION], University of Mindanao – College of Computing Education
**Examination:** Exam 3 (Weeks 6–7): Technical Documentation
**Submission date:** [DATE]
**Language / version:** Python 3.15.0, PyQt6 [VERSION]

---

## A. Program title and overview

**Program name:** LeMarcs Bar Management System

**Intended users:** A bar manager, cashier, or staff member who needs a simple way to keep track of suppliers, products, employees, customers, and sales without a spreadsheet or a database server.

This program is a desktop Python application for a small bar, with a graphical interface built in PyQt6. It keeps records for suppliers, categories, products, employees, customers, and transactions in an SQLite database. The user can create, view, update, delete, and search records. The program also checks the input, prevents some invalid deletions, updates stock when a sale is recorded, computes sales totals, and saves changes between runs. It is the improved version of the text-based, JSON-file program from Exam 2.

---

## B. Problem description

A bar handles many connected pieces of information every day: which supplier provides which product, how much stock is left, who processed a sale, and who bought what. When this is written on paper or in a loose notebook, records are easily lost, duplicated, or entered with mistakes (for example, a sale recorded for a product that does not exist, or a negative quantity).

The program was made to keep these records organized, check the values entered by the user, prevent deletion of records that are still being used, keep stock counts consistent with sales, and save the data so it is still available after closing the program.

| Stage | Description |
|---|---|
| **Inputs** | Button clicks, text typed in forms, drop-down selections, number boxes, and search text |
| **Processing** | Validates each value, converts it to the right type, checks links between tables and duplicates, checks and updates stock, and computes totals |
| **Outputs** | On-screen tables, dashboard counts and total sales, confirmation or error messages, and the updated `lemarcs.db` database |

---

## C. Program objectives

1. **Create** a new record in any of the six tables and save it to the database.
2. **Read** all records of a table in an on-screen table, and search them.
3. **Update** an existing record using a form already filled with its current values.
4. **Delete** a record only after confirmation and only when no other record depends on it.
5. **Calculate** each transaction's total and the overall sales total, **update stock** for every sale, and **reject invalid input** without crashing.

---

## D. Program requirements and features

### Implemented features

| Feature | Description |
|---|---|
<<<<<<< HEAD
| Graphical interface | Sidebar navigation, dashboard, six record screens, and add/edit forms in a dark, whiskey-inspired theme |
=======
| Graphical interface | Sidebar navigation, dashboard, six record screens, and add/edit forms |
>>>>>>> parent of 7953257 (Furnished)
| Six-table CRUD | Create, Read, Update, Delete for every table |
| Search | Filters the rows of the current table as the user types |
| Field validation | Text length, phone format, email format, whole numbers, positive prices, real calendar dates |
| Foreign-key checking | Drop-down lists offer existing records, and SQLite enforces the links |
| Unique category name | Two categories cannot share the same name (case-insensitive) |
| Safe delete | A record that is still referenced cannot be deleted; delete asks for Yes/No confirmation |
| Auto-increment IDs | SQLite assigns IDs; an ID is not reused after a delete |
| Stock control | A sale reduces stock; editing or deleting a sale adjusts it back; overselling is refused |
| Transaction totals | Each sale stores its unit price; the dashboard shows total sales |
| Persistence | Data is saved in `lemarcs.db` |
| Data import | On the first run, records from the Exam 2 `bar_data.json` are copied into the database |

### Assumptions and limitations

- One user at a time; the program has no login.
- Each transaction contains **one product** (a deliberate simplification).
- Imported sales take the product's price at the time of import, and their quantities are not deducted from the imported stock.
- Money is stored as `REAL`, which can have small rounding differences.
- A damaged database file is not repaired or backed up automatically.
- Sample data uses fictional names and `example.com` e-mail addresses only.

### Planned enhancements (not implemented)

- User login and roles.
- Multi-item transactions (a separate order-line table).
- Low-stock warnings, sorting and date filtering.
- Printed receipts, reports, and database backup.

### Complete workflow: recording a sale

1. The user opens **Transactions** and clicks **+ Add Record**.
2. The user selects the customer, employee and product, then enters quantity, date and payment method.
3. The user clicks **Save**.
4. `RecordDialog.save()` collects the inputs and creates a `Transaction` object, which validates them.
5. `Database.add()` starts a database transaction.
6. The available stock is checked and reduced.
7. The sale is inserted with the product's current price as `unit_price`.
8. Both changes are committed together. On any error, both are rolled back.
9. The table and dashboard refresh and a success message appears.

---

## E. Program structure and modules

```text
LeMarcs-SQLite/
├── gui.py               # main program: windows, forms, buttons, messages
├── models.py            # record classes and input validation
├── database.py          # SQLite tables, CRUD operations, stock rules
<<<<<<< HEAD
├── theme.py             # colors and styles of the interface
=======
>>>>>>> parent of 7953257 (Furnished)
├── bar_data.json        # old Exam 2 data, imported on the first run
├── lemarcs.db           # database (created automatically)
├── requirements.txt     # required package (PyQt6)
└── tests/
    └── test_database.py # automated tests
```

| File | Purpose |
|---|---|
| `gui.py` | Entry point. Holds `MainWindow` and `RecordDialog`. Run with `python gui.py`. |
| `models.py` | Defines one class per record type and the `validate()` function. |
| `database.py` | The only file that runs SQL. Creates tables, saves records, and applies stock rules. |
<<<<<<< HEAD
| `theme.py` | Holds the Qt style sheet (colors, fonts, button and table styles) so the look can be changed in one place. |
=======
>>>>>>> parent of 7953257 (Furnished)

**How the modules work together:** `gui.py` imports `Database` and `MODELS`. The window opens one `Database` object. A form builds a record object, which validates the input, and passes it to the database. This keeps the screen, the checking, and the saving separate.

```python
from database import Database
from models import MODELS
```

---

## F. Object-oriented program design

```text
Record (abstract)
 |-- Supplier
 |-- Category
 |-- Product
 |-- Transaction
 +-- Person
      |-- Employee
      +-- Customer

MainWindow --uses--> Database --creates--> Record objects
MainWindow --opens--> RecordDialog --uses--> Database and Record classes
```

| Class | Responsibility | Key attributes | Key methods |
|---|---|---|---|
| `Record` | Common validation and data access | `_id`, `_values`, `fields` | `get`, `to_dict`, `from_row`, `display_name` |
| `Supplier`, `Category` | Describe suppliers and product groups | `table`, `fields` | `display_name` |
| `Product` | Item for sale, with price and stock | `fields` | `display_name` (shows stock) |
| `Person` | Shared name behavior | inherited | `full_name`, `display_name` |
| `Employee`, `Customer` | Staff and buyers | `fields` | `display_name` (Employee adds position) |
| `Transaction` | One sale of one product | `fields` | `display_name` |
| `Database` | All SQLite work and stock rules | `__connection` | `add`, `get`, `rows`, `update`, `delete`, `total_sales` |
| `RecordDialog` | Add/edit form (extends `QDialog`) | `db`, `model`, `inputs` | `create_input`, `save` |
| `MainWindow` | Navigation, tables, dashboard (extends `QMainWindow`) | `db`, `pages` | `refresh_table`, `add_record`, `edit_record`, `delete_record` |

**Objects and constructors.** An object such as `Product(values)` represents one record. The shared constructor in `Record` validates every field before the object can be used.

```python
def __init__(self, values, record_id=None):
    self._id = record_id
    self._values = {}
    for key, label, kind, required in self.fields:
        value = values.get(key)
        raw = "" if value is None else str(value).strip()
        if raw == "":
            if required:
                raise ValueError(f"{label} is required.")
            if kind == "date":
                self._values[key] = date.today().isoformat()
            elif kind == "int_nonneg":
                self._values[key] = 0
            else:
                self._values[key] = ""
            continue
        try:
            self._values[key] = validate(kind, raw)
        except ValueError as error:
            raise ValueError(f"{label}: {error}") from None
```

**Encapsulation** keeps data and the work on it inside a class. `Database.__connection` is private, so the interface must use `Database` methods instead of running SQL itself. `Record` keeps its values in `_values` (protected by convention) and returns only a copy.

```python
def to_dict(self):
    """Return a copy, so outside code cannot change the object's data."""
    return dict(self._values)
```

**Inheritance** lets classes reuse code. All record classes inherit from `Record`, and `Employee` and `Customer` also inherit `full_name()` from `Person`.

```python
class Person(Record):
    def full_name(self):
        return f"{self.get('first_name')} {self.get('last_name')}"

    def display_name(self):
        return self.full_name()
```

**Polymorphism** means the same method call can behave differently. Each class provides its own `display_name()` result, so one loop can fill any drop-down list.

```python
for row in self.db.all(parent_table):
    combo.addItem(f"#{row.record_id} - {row.display_name()}", row.record_id)
```

---

## G. Data structures

### Tuple – fixed field definitions

A tuple is immutable, so it is ideal for information that must **not** change while the program runs, such as the fields of each record class.

```python
# each field: (key, form label, data kind, required?)
("quantity", "Quantity", "int_pos", True)
```

### Dictionary – record values and the class lookup

A dictionary stores data as **key → value** pairs. Each object keeps its values in a dictionary, and `MODELS` finds the right class from a table name.

```python
MODELS = {
    cls.table: cls
    for cls in (Supplier, Category, Product, Employee, Customer, Transaction)
}
```

### List – rows returned by the database

`Database.rows()` returns a list of dictionaries, which the interface loops through to fill a table.

---

## H. Functions and methods

| File | Function / method | Purpose |
|---|---|---|
| `models.py` | `validate(kind, raw)` | Check and convert one value; raise `ValueError` if invalid |
| `models.py` | `get`, `to_dict`, `from_row` | Read record values, or build an object from a database row |
| `models.py` | `display_name` | Short name for drop-downs and confirmations |
| `database.py` | `add`, `update`, `delete` | Create, update, delete with commit or rollback |
| `database.py` | `rows`, `get`, `all`, `count`, `total_sales` | Retrieve records and summaries |
| `database.py` | `__take_stock`, `__return_stock` | Keep stock consistent with sales |
| `gui.py` | `create_input`, `save` | Build form controls and save the form |
| `gui.py` | `refresh_table`, `refresh_dashboard`, `search_records` | Show and filter data |
| `gui.py` | `add_record`, `edit_record`, `delete_record` | Respond to the buttons |

### Code excerpt – protecting stock

```python
def __take_stock(self, product_id, quantity):
    product = self.__require("products", product_id)
    if quantity > product["quantity_in_stock"]:
        raise ValueError(
            f"Not enough stock. Only {product['quantity_in_stock']} available.")
    self.__connection.execute(
        "UPDATE products SET quantity_in_stock = quantity_in_stock - ? "
        "WHERE product_id = ?", (quantity, product_id))
    return product["price"]
```

The quantity is checked before stock is reduced. If it is too large, an error is raised and nothing is saved.

---

## I. SQLite database design and CRUD

| Item | Detail |
|---|---|
| File name | `lemarcs.db` |
| Location | Same folder as the program files |
| Connection | Opened when the window starts, closed when it closes |
| Persistence | Records remain between runs |

### Relationships

```text
suppliers  1 --- * products
categories 1 --- * products
products   1 --- * transactions
customers  1 --- * transactions
employees  1 --- * transactions
```

### Table definitions

```sql
CREATE TABLE IF NOT EXISTS suppliers (
    supplier_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_name TEXT NOT NULL,
    phone         TEXT NOT NULL,
    email         TEXT NOT NULL DEFAULT '',
    address       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS categories (
    category_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT NOT NULL UNIQUE COLLATE NOCASE,
    description   TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS products (
    product_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_id       INTEGER NOT NULL REFERENCES suppliers(supplier_id),
    category_id       INTEGER NOT NULL REFERENCES categories(category_id),
    product_name      TEXT NOT NULL,
    quantity_in_stock INTEGER NOT NULL DEFAULT 0 CHECK (quantity_in_stock >= 0),
    price             REAL NOT NULL CHECK (price > 0)
);

CREATE TABLE IF NOT EXISTS employees (
    employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name  TEXT NOT NULL,
    last_name   TEXT NOT NULL,
    position    TEXT NOT NULL,
    phone       TEXT NOT NULL,
    hire_date   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name  TEXT NOT NULL,
    last_name   TEXT NOT NULL,
    phone       TEXT NOT NULL,
    email       TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS transactions (
    transaction_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id      INTEGER NOT NULL REFERENCES customers(customer_id),
    employee_id      INTEGER NOT NULL REFERENCES employees(employee_id),
    product_id       INTEGER NOT NULL REFERENCES products(product_id),
    quantity         INTEGER NOT NULL CHECK (quantity > 0),
    transaction_date TEXT NOT NULL,
    payment_method   TEXT NOT NULL,
    unit_price       REAL NOT NULL CHECK (unit_price > 0)
);
```

- **Primary keys** identify each row; **foreign keys** are enforced with `PRAGMA foreign_keys = ON`.
- **Constraints:** `NOT NULL`, `UNIQUE` category names, and `CHECK` rules on stock, price, and quantity.
- `unit_price` is stored with each sale so later price changes do not alter past totals.

### CRUD operations

User values are passed as `?` parameters. Table and column names come only from the class definitions.

**Create**

```python
def __insert(self, table, values):
    columns = ", ".join(values)
    marks = ", ".join("?" for _ in values)
    cursor = self.__connection.execute(
        f"INSERT INTO {table} ({columns}) VALUES ({marks})",
        tuple(values.values()),
    )
    return cursor.lastrowid
```

```python
def add(self, record):
    try:
        with self.__connection:  # commit on success, rollback on error
            values = record.to_dict()
            if record.table == "transactions":
                values["unit_price"] = self.__take_stock(
                    values["product_id"], values["quantity"])
            return self.__insert(record.table, values)
    except sqlite3.IntegrityError as error:
        raise ValueError(self.__explain(error)) from None
```

**Retrieve**

```python
def rows(self, table):
    model = MODELS[table]
    extra = ", quantity * unit_price AS total" if table == "transactions" else ""
    return [dict(row) for row in self.__connection.execute(
        f"SELECT *{extra} FROM {model.table} ORDER BY {model.id_field}")]
```

**Update**

```python
def __update(self, model, record_id, values):
    assignments = ", ".join(f"{key} = ?" for key in values)
    self.__connection.execute(
        f"UPDATE {model.table} SET {assignments} WHERE {model.id_field} = ?",
        (*values.values(), record_id),
    )
```

```python
def update(self, record):
    model = type(record)
    try:
        with self.__connection:
            old = self.__require(model.table, record.record_id)
            values = record.to_dict()
            if model.table == "transactions":
                self.__return_stock(old["product_id"], old["quantity"])
                price = self.__take_stock(
                    values["product_id"], values["quantity"])
                same_product = values["product_id"] == old["product_id"]
                values["unit_price"] = old["unit_price"] if same_product else price
            self.__update(model, record.record_id, values)
    except sqlite3.IntegrityError as error:
        raise ValueError(self.__explain(error)) from None
```

**Delete**

```python
def delete(self, table, record_id):
    model = MODELS[table]
    try:
        with self.__connection:
            old = self.__require(table, record_id)
            if table == "transactions":
                self.__return_stock(old["product_id"], old["quantity"])
            self.__connection.execute(
                f"DELETE FROM {model.table} WHERE {model.id_field} = ?",
                (record_id,),
            )
    except sqlite3.IntegrityError as error:
        raise ValueError(self.__explain(error)) from None
```

**Commit and rollback:** `with self.__connection:` commits when the block succeeds and rolls back when it raises an error. A sale and its stock change are therefore saved together or not at all.

---

## J. PyQt6 GUI design and integration

| Screen | Purpose | Main controls |
|---|---|---|
| Sidebar | Navigation | `QPushButton` |
| Dashboard | Counts and sales total | `QLabel`, `QFrame` cards |
| Record screens (6) | List and manage records | `QTableWidget`, `QLineEdit`, `QPushButton` |
| Add/Edit form | Data entry | `QLineEdit`, `QComboBox`, `QSpinBox`, `QDoubleSpinBox`, `QDialogButtonBox` |
| Messages | Feedback | `QMessageBox` |

**Layouts:** `QHBoxLayout`, `QVBoxLayout`, `QFormLayout`, and `QStackedWidget` for switching pages.

<<<<<<< HEAD
**Appearance:** The interface uses a dark, whiskey-inspired style (charcoal background, amber accents, cream text, serif headings) defined in `theme.py` and applied with `app.setStyleSheet()`. Controls are given an object name, such as `Nav`, `Secondary`, or `Delete`, so the style sheet can style each kind separately.

=======
>>>>>>> parent of 7953257 (Furnished)
### Signals and slots

| Signal | Slot |
|---|---|
| Sidebar button `clicked` | `open_table` / `open_dashboard` |
| Add / Edit / Delete `clicked` | `add_record` / `edit_record` / `delete_record` |
| Search `textChanged` | `search_records` |
| Dialog `accepted` / `rejected` | `save` / `reject` |

**Flow:** user action → event handler → validation → `Database` method → SQLite → table refresh and message.

### Screenshots

All screenshots are compiled in the attached PDF, `CS26_Exam3_Soriano_Suano.pdf`. The figure numbers below match the figure labels in that PDF.

- Figure 1. Dashboard
- Figure 2. Products screen
- Figure 3. Add Transaction form
- Figure 4. Not enough stock message
- Figure 5. Invalid phone message
- Figure 6. Cannot delete message
- Figure 7. Search and edit
- Figure 8. Record kept after reopening
- Figure 9. Automated test output

<<<<<<< HEAD
---
=======
![Add Transaction form](screenshots/03_add_transaction.png)
*Figure 3. Add Transaction form*
>>>>>>> parent of 7953257 (Furnished)

## K. Error handling

### Input-validation errors (expected, caused by the user)

The record classes and `Database` raise `ValueError`. The form catches it, shows a warning, and stays open for correction.

<<<<<<< HEAD
```python
except ValueError as error:
    QMessageBox.warning(self, "Invalid Input", str(error))
```

| Expected error | Handling |
|---|---|
| Letters or negative values in number boxes | The number box does not accept them |
| Blank required field | "… is required." |
| Bad phone / email format | Regular-expression check and warning |
| Impossible date | "Use YYYY-MM-DD format." |
| Quantity larger than stock | "Not enough stock." |
| Duplicate category name | "That name already exists." |
| Deleting a record in use | "Cannot Delete" warning |
| Edit or delete with no row selected | "Please select a record first." |

### Environment and database errors

Other `sqlite3.Error` problems while saving or deleting appear in a "Database Error" dialog. Problems while opening the program appear in a "Startup Error" dialog.

---

=======
![Search and edit](screenshots/07_search_edit.png)
*Figure 7. Search and edit*

![Record kept after reopening](screenshots/08_after_reopen.png)
*Figure 8. Record kept after reopening*

![Automated test output](screenshots/09_tests_passed.png)
*Figure 9. Automated test output*

---

## K. Error handling

### Input-validation errors (expected, caused by the user)

The record classes and `Database` raise `ValueError`. The form catches it, shows a warning, and stays open for correction.

```python
except ValueError as error:
    QMessageBox.warning(self, "Invalid Input", str(error))
```

| Expected error | Handling |
|---|---|
| Letters or negative values in number boxes | The number box does not accept them |
| Blank required field | "… is required." |
| Bad phone / email format | Regular-expression check and warning |
| Impossible date | "Use YYYY-MM-DD format." |
| Quantity larger than stock | "Not enough stock." |
| Duplicate category name | "That name already exists." |
| Deleting a record in use | "Cannot Delete" warning |
| Edit or delete with no row selected | "Please select a record first." |

### Environment and database errors

Other `sqlite3.Error` problems while saving or deleting appear in a "Database Error" dialog. Problems while opening the program appear in a "Startup Error" dialog.

---

>>>>>>> parent of 7953257 (Furnished)
## L. Testing, debugging, and results

### Automated tests (logic and database)

**Test method:** Each test used a temporary database with the sample data. Command: `python -m unittest discover -s tests -v`. Observed on Linux with Python 3.13.18: **12 tests ran, all passed.** These tests do not cover the interface.

| ID | Feature | Input / precondition | Expected | Actual (observed) | Status |
|---|---|---|---|---|---|
| T1 | CRUD | Add, rename, delete category "Wine" | Each change is stored | As expected | Pass |
| T2 | Sale | Sell 5 of product 1 | Stock falls by 5 | As expected | Pass |
| T3 | Oversell | Quantity = stock + 1 | Rejected; stock and sale count unchanged | As expected | Pass |
| T4 | Boundary | Quantity = all stock | Accepted; stock 0 | As expected | Pass |
| T5 | Edit/delete sale | Sell 5, change to 2, delete | Stock down 2, then restored | As expected | Pass |
| T6 | Failed edit | Change quantity to 100000 | Rejected; stock unchanged | As expected | Pass |
| T7 | Price history | Change product price to 200 | Old sale total unchanged | As expected | Pass |
| T8 | Foreign key | Delete supplier 1 (has products) | Blocked | As expected | Pass |
| T9 | Duplicate | Add category "beer" | Rejected | As expected | Pass |
| T10 | Validation | Phone `-------`, email `abc`, empty name | Rejected | As expected | Pass |
| T11 | Foreign key | Sale of product 999 | Rejected | As expected | Pass |
| T12 | Persistence | Add category, reopen database | Kept; sample data not re-imported | As expected (3 categories) | Pass |

Evidence: `tests/test_database.py`, Figure 9.

### GUI tests

| ID | Steps | Expected | Actual | Status | Evidence |
|---|---|---|---|---|---|
| G1 | Start with fresh sample data | 3 products, 2 suppliers, 2 customers, 3 transactions | [ ] | [ ] | Fig. 1 |
| G2 | Sell 5 Red Horse Beer | Success message; stock falls by 5 | [ ] | [ ] | Fig. 2, 3 |
| G3 | Sell more than the stock | "Not enough stock"; form stays open | [ ] | [ ] | Fig. 4 |
| G4 | Add supplier with phone `-------` | Invalid phone warning | [ ] | [ ] | Fig. 5 |
| G5 | Delete a supplier that has products | "Cannot Delete" warning | [ ] | [ ] | Fig. 6 |
| G6 | Search, then edit the matching row | The correct record opens | [ ] | [ ] | Fig. 7 |
| G7 | Close and reopen the program | Added records remain | [ ] | [ ] | Fig. 8 |

### Debugging observation

**What was observed:** In the Exam 2 version, raising a product's price changed the total of a past sale from 270.00 to 600.00.

**Cause:** The total was calculated from the product's current price because the sale did not store its own price.

**Correction:** A `unit_price` column was added and filled when the sale is made.

**Verification:** Automated test T7 passes: the old total stays the same after the price change.

**Another issue corrected:** Sales did not reduce stock. This is now handled by `__take_stock()` and checked by tests T2, T3, and T5.

---

## M. Conclusion

The program manages six related tables through a graphical interface, supports create, read, update, and delete operations, validates input, protects referenced records, controls stock, and saves data in SQLite. The automated tests confirm the logic and database behavior; the interface is checked by the GUI tests in Section L. Separating the interface, record classes, and database code made the program easier to organize and test.

**Limitations:** one product per transaction, no login, one user at a time, no automatic database backup, and money stored as `REAL`.

**Possible improvements:**
1. Add login and user roles.
2. Allow several products in one transaction.
3. Add reports, receipts, and low-stock warnings.

---

## N. References

- Python Software Foundation. *Python 3 documentation*, including `sqlite3`. https://docs.python.org/3/
- Python Software Foundation. *The Python Tutorial*: https://docs.python.org/3/tutorial/
- Riverbank Computing. *PyQt6 documentation*: https://www.riverbankcomputing.com/static/Docs/PyQt6/
- SQLite. *Foreign key support*: https://www.sqlite.org/foreignkeys.html
- Course materials and class discussions in CS 26 – Software Development Fundamentals were used to guide the program design, testing approach, and documentation format.
- Bro Code (YouTube channel). Python programming tutorials – the main learning reference for the Python fundamentals used in this program.
- **Acknowledgment of assistance:** Claude (Anthropic) and Perplexity were used to refine documentation and assist in coding, reviewing, and debugging. For Exam 3, Claude converted the storage to SQLite, added the record and database classes, fixed defects, wrote the automated tests, and drafted this document.

**Development notes:** The program and documentation were developed by Marc F. Soriano and Allen Dave L. Suano with the assistance acknowledged above.
