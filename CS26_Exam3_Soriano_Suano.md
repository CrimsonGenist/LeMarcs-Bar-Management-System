# LeMarcs Bar Management System

## 1. Project Information

| Item | Detail |
|---|---|
| Student name(s) | [YOUR NAME(S)] |
| Course / Section | CS 26 – Software Development Fundamentals / [SECTION] |
| Examination | Exam 3: Technical Documentation |
| Submission date | [DATE] |
| Python version | [run `python --version`] |
| PyQt version | PyQt6 [run `pip show PyQt6`] |

## 2. System Overview and Objectives

**Problem.** A small bar needs to track its suppliers, products, staff, customers and sales. Records kept by hand can disagree with each other, for example a sale that is not reflected in the stock count.

**Target users.** The bar manager and cashiers.

**Purpose.** A desktop application that keeps these records in one SQLite database and updates stock when a sale is recorded.

**Objectives**

1. Provide create, retrieve, update and delete screens for six kinds of records.
2. Deduct stock automatically on each sale and refuse to sell more than is available.
3. Reject invalid input and protect records that other records depend on.
4. Preserve the price charged on past sales when a product price changes.

**Key features:** dashboard with record counts and total sales, six record screens, search, input validation, stock control.

**Input – Process – Output**

| Input | Process | Output |
|---|---|---|
| Form entries (names, prices, quantities, selections) | Validate, apply stock rules, run SQL | Updated tables, dashboard totals, success or error messages |

## 3. Functional Requirements and Workflow

| ID | Requirement | Status |
|---|---|---|
| FR1 | Add, view, edit and delete the six record types | Implemented |
| FR2 | Search the records shown in a table | Implemented |
| FR3 | Validate phone, email, date, number and required fields | Implemented |
| FR4 | Deduct stock on a sale; return it when a sale is edited or deleted | Implemented |
| FR5 | Block deletion of records still in use | Implemented |
| FR6 | Show record counts and total sales value | Implemented |
| FR7 | User login and roles | Planned (not implemented) |
| FR8 | Several products in one sale | Planned (not implemented) |
| FR9 | Printed receipts and reports | Planned (not implemented) |

**Complete transaction (recording a sale)**

1. The user opens **Transactions** and clicks **+ Add Record**.
2. The user selects the customer, employee and product, then enters quantity, date and payment method.
3. The user clicks **Save**.
4. `RecordDialog.save()` collects the inputs and creates a `Transaction` object, which validates them.
5. `Database.add()` starts a database transaction.
6. The available stock is checked and reduced.
7. The sale is inserted with the product's current price as `unit_price`.
8. Both changes are committed together. On any error, both are rolled back.
9. The table and dashboard refresh and a success message appears.

## 4. OOP Design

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

### 4.1 Classes, Attributes, and Methods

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

### 4.2 Encapsulation, Inheritance, and Polymorphism

**Objects and constructors.** `Product(values)` creates one product object. The constructor in `Record` validates every field, so an object built from user input cannot hold invalid format data.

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

**Encapsulation.** `Database.__connection` is private (name-mangled), so the GUI must use `Database` methods instead of running SQL itself. `Record` keeps its data in `_values` (protected by convention) and returns only a copy:

```python
def to_dict(self):
    """Return a copy, so outside code cannot change the object's data."""
    return dict(self._values)
```

**Inheritance.** All record classes inherit validation from `Record`. `Employee` and `Customer` also inherit from `Person`:

```python
class Person(Record):
    def full_name(self):
        return f"{self.get('first_name')} {self.get('last_name')}"

    def display_name(self):
        return self.full_name()
```

**Polymorphism.** Each class answers `display_name()` in its own way. The form fills any drop-down with the same line of code, without checking which class it has:

```python
for row in self.db.all(parent_table):
    combo.addItem(f"#{row.record_id} - {row.display_name()}", row.record_id)
```

**Collaboration.** During a sale, `RecordDialog` builds a `Transaction`, `Database` stores it and adjusts the product stock, and `MainWindow` refreshes the screen.

## 5. SQLite Database Design

The database file is `lemarcs.db`, created beside the program on first run. At that time the records in `bar_data.json` (the earlier version's storage) are imported once. Imported sales take the product's price at import as `unit_price`, and their quantities are **not** deducted from the imported stock.

### 5.1 Tables and Relationships

```text
suppliers  1 --- * products
categories 1 --- * products
products   1 --- * transactions
customers  1 --- * transactions
employees  1 --- * transactions
```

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

- **Primary keys** identify each row. `AUTOINCREMENT` prevents reuse of deleted IDs.
- **Foreign keys** are enforced with `PRAGMA foreign_keys = ON`.
- **Constraints:** `NOT NULL`, `UNIQUE` category names (ignoring case), and `CHECK` rules against negative stock and non-positive price or quantity.
- `unit_price` is stored with each sale so later price changes do not alter history. The total is calculated as `quantity * unit_price`.

### 5.2 CRUD Operations and Transactions

Table and column names come only from the class definitions. User values are always passed as `?` parameters.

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

**Stock rule**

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

**Connection, commit and rollback.** One connection is opened when the window starts and closed when it closes. `with self.__connection:` commits if the block succeeds and rolls back if it raises an error. Integrity errors are converted to readable messages; other `sqlite3.Error` problems are shown in a "Database Error" dialog.

## 6. PyQt GUI Design and Integration

| Screen | Purpose | Main controls |
|---|---|---|
| Sidebar | Navigation | `QPushButton` |
| Dashboard | Counts and sales total | `QLabel`, `QFrame` cards |
| Record screens (6) | List and manage records | `QTableWidget`, `QLineEdit` search, `QPushButton` |
| Add/Edit dialog | Data entry | `QLineEdit`, `QComboBox`, `QSpinBox`, `QDoubleSpinBox`, `QDialogButtonBox` |
| Messages | Feedback | `QMessageBox` |

**Layouts:** `QHBoxLayout` (sidebar and content), `QVBoxLayout` (pages), `QFormLayout` (dialog fields), `QStackedWidget` (switching pages).

**Signals and slots**

| Signal | Slot |
|---|---|
| Sidebar button `clicked` | `open_table` / `open_dashboard` |
| Add / Edit / Delete `clicked` | `add_record` / `edit_record` / `delete_record` |
| Search `textChanged` | `search_records` |
| Dialog `accepted` / `rejected` | `save` / `reject` |

**Flow:** user action → event handler → record class validation → `Database` method → SQLite → table refresh and message.

**Screenshots**

![Dashboard](screenshots/01_dashboard.png)
*Figure 1. Dashboard*

![Products screen](screenshots/02_products.png)
*Figure 2. Products screen*

![Add transaction dialog](screenshots/03_add_transaction.png)
*Figure 3. Add Transaction dialog*

![Not enough stock message](screenshots/04_no_stock.png)
*Figure 4. Not enough stock message*

![Invalid phone message](screenshots/05_invalid_phone.png)
*Figure 5. Invalid phone message*

![Cannot delete message](screenshots/06_cannot_delete.png)
*Figure 6. Cannot delete message*

## 7. Implemented Functions

| Function | Classes involved | Database effect |
|---|---|---|
| Add record | `RecordDialog`, record class, `Database.add` | `INSERT` |
| View and search | `MainWindow`, `Database.rows` | `SELECT` (search filters the displayed rows) |
| Edit record | `RecordDialog`, `Database.update` | `UPDATE` |
| Delete record | `MainWindow`, `Database.delete` | `DELETE` after confirmation |
| Record sale | `Transaction`, `Database.add` | `INSERT` and stock `UPDATE` |
| Dashboard | `MainWindow`, `count`, `total_sales` | `COUNT`, `SUM` |

**Validation and errors.** Format and required-field errors are raised by the record classes; stock, duplicate and link errors by `Database`. Both appear in a warning dialog, and the add/edit form stays open so the entry can be corrected. Number boxes also stop out-of-range values from being typed.

## 8. Testing, Debugging, and Results

### 8.1 Automated tests of the logic and database

Command: `python -m unittest discover -s tests -v`. Observed on Linux, Python 3.13.18: **12 tests ran, all passed.** Each test used a temporary database with the sample data. These tests do not exercise the GUI.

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

Evidence: `tests/test_database.py`.

### 8.2 GUI tests (to be run by the student)

| ID | Steps | Expected | Actual | Status | Evidence |
|---|---|---|---|---|---|
| G1 | Start the program | Dashboard shows 3 products, 2 suppliers, 2 customers, 3 transactions (fresh sample data) | [ ] | [ ] | Fig. 1 |
| G2 | Add a sale of 5 Red Horse Beer | Success message; stock falls by 5 | [ ] | [ ] | Fig. 2, 3 |
| G3 | Add a sale larger than the stock | "Not enough stock"; dialog stays open | [ ] | [ ] | Fig. 4 |
| G4 | Add supplier with phone `-------` | Invalid phone warning | [ ] | [ ] | Fig. 5 |
| G5 | Delete a supplier that has products | "Cannot Delete" warning | [ ] | [ ] | Fig. 6 |
| G6 | Search, then edit the matching row | The correct record opens | [ ] | [ ] | |
| G7 | Close and reopen the program | Added records remain | [ ] | [ ] | |

### 8.3 Debugging investigation: past sale totals changing

- **Symptom:** In the earlier JSON version, raising a product's price changed the total of a past sale from 270.00 to 600.00.
- **Cause:** The total was calculated from the product's *current* price; the sale did not store its own price.
- **Fix:** Added the `unit_price` column, filled when the sale is made.
- **Retest:** Test T7 passes; the old total stays the same after the price change.

A second defect found in the earlier version was that sales never reduced stock. It was fixed with `__take_stock()` and checked by T2, T3 and T5.

## 9. Conclusion and Limitations

The system meets the objectives at the database and logic level, as shown by the automated tests. GUI behavior is to be confirmed by the tests in Section 8.2.

**Limitations**

- One product per transaction.
- No login or user roles.
- Money is stored as `REAL`, which can have small rounding differences.
- Search filters only the rows already displayed.
- No backup or export feature.

**Future enhancements (not yet implemented):** login and roles, multi-item sales, receipts and reports, storing money as whole centavos.

## 10. References

- Python `sqlite3` documentation: https://docs.python.org/3/library/sqlite3.html
- PyQt6 documentation: https://www.riverbankcomputing.com/static/Docs/PyQt6/
- SQLite foreign key documentation: https://www.sqlite.org/foreignkeys.html
- AI assistance: Claude (Anthropic) was used to convert the storage to SQLite, add the record and database classes, fix defects, write the automated tests and draft this document.
- [Add any other resources used for the original application]
