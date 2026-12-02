"""SQLite storage for LeMarcs Bar Management System."""
import json
import os
import sqlite3

from models import MODELS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "lemarcs.db")
SEED_FILE = os.path.join(BASE_DIR, "bar_data.json")

SCHEMA = (
    """CREATE TABLE IF NOT EXISTS suppliers (
        supplier_id   INTEGER PRIMARY KEY AUTOINCREMENT,
        supplier_name TEXT NOT NULL,
        phone         TEXT NOT NULL,
        email         TEXT NOT NULL DEFAULT '',
        address       TEXT NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS categories (
        category_id   INTEGER PRIMARY KEY AUTOINCREMENT,
        category_name TEXT NOT NULL UNIQUE COLLATE NOCASE,
        description   TEXT NOT NULL DEFAULT ''
    )""",
    """CREATE TABLE IF NOT EXISTS products (
        product_id        INTEGER PRIMARY KEY AUTOINCREMENT,
        supplier_id       INTEGER NOT NULL REFERENCES suppliers(supplier_id),
        category_id       INTEGER NOT NULL REFERENCES categories(category_id),
        product_name      TEXT NOT NULL,
        quantity_in_stock INTEGER NOT NULL DEFAULT 0 CHECK (quantity_in_stock >= 0),
        price             REAL NOT NULL CHECK (price > 0)
    )""",
    """CREATE TABLE IF NOT EXISTS employees (
        employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name  TEXT NOT NULL,
        last_name   TEXT NOT NULL,
        position    TEXT NOT NULL,
        phone       TEXT NOT NULL,
        hire_date   TEXT NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS customers (
        customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name  TEXT NOT NULL,
        last_name   TEXT NOT NULL,
        phone       TEXT NOT NULL,
        email       TEXT NOT NULL DEFAULT ''
    )""",
    """CREATE TABLE IF NOT EXISTS transactions (
        transaction_id   INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id      INTEGER NOT NULL REFERENCES customers(customer_id),
        employee_id      INTEGER NOT NULL REFERENCES employees(employee_id),
        product_id       INTEGER NOT NULL REFERENCES products(product_id),
        quantity         INTEGER NOT NULL CHECK (quantity > 0),
        transaction_date TEXT NOT NULL,
        payment_method   TEXT NOT NULL,
        unit_price       REAL NOT NULL CHECK (unit_price > 0)
    )""",
)

# Parents come before children so foreign keys are satisfied while seeding.
SEED_ORDER = ("suppliers", "categories", "products",
              "employees", "customers", "transactions")


class Database:
    """The only class that talks to SQLite."""

    def __init__(self, path=DB_FILE, seed_path=SEED_FILE):
        self.__connection = sqlite3.connect(path)
        self.__connection.row_factory = sqlite3.Row
        self.__connection.execute("PRAGMA foreign_keys = ON")
        self.__create_tables()
        self.__seed(seed_path)

    def close(self):
        self.__connection.close()

    def __create_tables(self):
        with self.__connection:
            for statement in SCHEMA:
                self.__connection.execute(statement)

    def __seed(self, seed_path):
        """On first run only, copy the records from the old JSON file."""
        if self.__connection.execute("PRAGMA user_version").fetchone()[0]:
            return
        data = {}
        if seed_path and os.path.exists(seed_path):
            with open(seed_path, encoding="utf-8") as file:
                data = json.load(file)
        with self.__connection:  # all rows are saved, or none
            prices = {}
            for table in SEED_ORDER:
                for row in data.get(table, []):
                    row = dict(row)
                    if table == "products":
                        prices[row["product_id"]] = row["price"]
                    if table == "transactions":
                        row["unit_price"] = prices[row["product_id"]]
                    self.__insert(table, row)
            self.__connection.execute("PRAGMA user_version = 1")

    # Table and column names come only from the fixed class definitions.
    # Every value from the user is passed as a ? parameter.
    def __insert(self, table, values):
        columns = ", ".join(values)
        marks = ", ".join("?" for _ in values)
        cursor = self.__connection.execute(
            f"INSERT INTO {table} ({columns}) VALUES ({marks})",
            tuple(values.values()),
        )
        return cursor.lastrowid

    def __update(self, model, record_id, values):
        assignments = ", ".join(f"{key} = ?" for key in values)
        self.__connection.execute(
            f"UPDATE {model.table} SET {assignments} WHERE {model.id_field} = ?",
            (*values.values(), record_id),
        )

    # ---------- Retrieve ----------
    def rows(self, table):
        model = MODELS[table]
        extra = ", quantity * unit_price AS total" if table == "transactions" else ""
        return [dict(row) for row in self.__connection.execute(
            f"SELECT *{extra} FROM {model.table} ORDER BY {model.id_field}")]

    def get(self, table, record_id):
        model = MODELS[table]
        row = self.__connection.execute(
            f"SELECT * FROM {model.table} WHERE {model.id_field} = ?",
            (record_id,),
        ).fetchone()
        return model.from_row(row) if row else None

    def all(self, table):
        return [MODELS[table].from_row(row) for row in self.rows(table)]

    def count(self, table):
        return self.__connection.execute(
            f"SELECT COUNT(*) FROM {MODELS[table].table}").fetchone()[0]

    def total_sales(self):
        return self.__connection.execute(
            "SELECT COALESCE(SUM(quantity * unit_price), 0) FROM transactions"
        ).fetchone()[0]

    # ---------- Create / Update / Delete ----------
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

    # ---------- Helpers ----------
    def __require(self, table, record_id):
        model = MODELS[table]
        row = self.__connection.execute(
            f"SELECT * FROM {model.table} WHERE {model.id_field} = ?",
            (record_id,),
        ).fetchone()
        if row is None:
            raise ValueError(f"{model.title} #{record_id} no longer exists.")
        return row

    def __take_stock(self, product_id, quantity):
        product = self.__require("products", product_id)
        if quantity > product["quantity_in_stock"]:
            raise ValueError(
                f"Not enough stock. Only {product['quantity_in_stock']} available.")
        self.__connection.execute(
            "UPDATE products SET quantity_in_stock = quantity_in_stock - ? "
            "WHERE product_id = ?", (quantity, product_id))
        return product["price"]

    def __return_stock(self, product_id, quantity):
        self.__connection.execute(
            "UPDATE products SET quantity_in_stock = quantity_in_stock + ? "
            "WHERE product_id = ?", (quantity, product_id))

    @staticmethod
    def __explain(error):
        message = str(error)
        if "FOREIGN KEY" in message:
            return ("This action breaks a link between records. A record that "
                    "is still in use cannot be deleted.")
        if "UNIQUE" in message:
            return "That name already exists."
        return f"The database rejected the data: {message}"
