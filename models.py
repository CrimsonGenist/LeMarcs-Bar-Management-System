"""Record classes and input validation for LeMarcs Bar Management System."""
import math
import re
from abc import ABC, abstractmethod
from datetime import date, datetime


def validate(kind, raw):
    """Convert text typed by the user into a clean value, or raise ValueError."""
    if kind == "text":
        if len(raw) > 100:
            raise ValueError("Maximum of 100 characters.")
        return raw
    if kind == "phone":
        digits = sum(ch.isdigit() for ch in raw)
        if not re.fullmatch(r"[0-9+\- ]{7,20}", raw) or digits < 7:
            raise ValueError("Phone needs 7-20 characters with at least 7 digits.")
        return raw
    if kind == "email":
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", raw):
            raise ValueError("Enter a valid email address.")
        return raw
    if kind in ("int_pos", "int_nonneg") or kind.startswith("fk:"):
        try:
            number = int(raw)
        except ValueError:
            raise ValueError("Enter a whole number.") from None
        minimum = 0 if kind == "int_nonneg" else 1
        if number < minimum:
            raise ValueError(f"Value must be at least {minimum}.")
        return number
    if kind == "money":
        try:
            amount = float(raw)
        except ValueError:
            raise ValueError("Enter a valid price.") from None
        if not math.isfinite(amount) or round(amount, 2) <= 0:
            raise ValueError("Price must be greater than 0.")
        return round(amount, 2)
    if kind == "date":
        try:
            return datetime.strptime(raw, "%Y-%m-%d").date().isoformat()
        except ValueError:
            raise ValueError("Use YYYY-MM-DD format.") from None
    raise ValueError(f"Unknown field type '{kind}'.")


class Record(ABC):
    """Base class shared by every kind of record."""

    table = ""
    id_field = ""
    title = ""
    plural = ""
    # Each field is (name, label, kind, required)
    fields = ()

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

    @property
    def record_id(self):
        return self._id

    def get(self, key):
        return self._values[key]

    def to_dict(self):
        """Return a copy, so outside code cannot change the object's data."""
        return dict(self._values)

    @classmethod
    def from_row(cls, row):
        """Build an object from a database row without re-validating it."""
        record = cls.__new__(cls)
        record._id = row[cls.id_field]
        record._values = {field[0]: row[field[0]] for field in cls.fields}
        return record

    @abstractmethod
    def display_name(self):
        """Short name shown in drop-down lists. Each subclass defines its own."""


class Supplier(Record):
    table, id_field = "suppliers", "supplier_id"
    title, plural = "Supplier", "Suppliers"
    fields = (
        ("supplier_name", "Supplier name", "text", True),
        ("phone", "Phone", "phone", True),
        ("email", "Email (optional)", "email", False),
        ("address", "Address", "text", True),
    )

    def display_name(self):
        return self.get("supplier_name")


class Category(Record):
    table, id_field = "categories", "category_id"
    title, plural = "Category", "Categories"
    fields = (
        ("category_name", "Category name", "text", True),
        ("description", "Description (optional)", "text", False),
    )

    def display_name(self):
        return self.get("category_name")


class Product(Record):
    table, id_field = "products", "product_id"
    title, plural = "Product", "Products"
    fields = (
        ("supplier_id", "Supplier", "fk:suppliers", True),
        ("category_id", "Category", "fk:categories", True),
        ("product_name", "Product name", "text", True),
        ("quantity_in_stock", "Quantity in stock", "int_nonneg", False),
        ("price", "Price per unit", "money", True),
    )

    def display_name(self):
        return f"{self.get('product_name')} ({self.get('quantity_in_stock')} in stock)"


class Person(Record):
    """Shared behavior for records that describe a person."""

    def full_name(self):
        return f"{self.get('first_name')} {self.get('last_name')}"

    def display_name(self):
        return self.full_name()


class Employee(Person):
    table, id_field = "employees", "employee_id"
    title, plural = "Employee", "Employees"
    fields = (
        ("first_name", "First name", "text", True),
        ("last_name", "Last name", "text", True),
        ("position", "Position", "text", True),
        ("phone", "Phone", "phone", True),
        ("hire_date", "Hire date (YYYY-MM-DD)", "date", True),
    )

    def display_name(self):
        return f"{self.full_name()} - {self.get('position')}"


class Customer(Person):
    table, id_field = "customers", "customer_id"
    title, plural = "Customer", "Customers"
    fields = (
        ("first_name", "First name", "text", True),
        ("last_name", "Last name", "text", True),
        ("phone", "Phone", "phone", True),
        ("email", "Email (optional)", "email", False),
    )


class Transaction(Record):
    table, id_field = "transactions", "transaction_id"
    title, plural = "Transaction", "Transactions"
    fields = (
        ("customer_id", "Customer", "fk:customers", True),
        ("employee_id", "Employee", "fk:employees", True),
        ("product_id", "Product", "fk:products", True),
        ("quantity", "Quantity", "int_pos", True),
        ("transaction_date", "Date (YYYY-MM-DD)", "date", False),
        ("payment_method", "Payment method", "text", True),
    )

    def display_name(self):
        return f"Sale of {self.get('quantity')} on {self.get('transaction_date')}"


MODELS = {
    cls.table: cls
    for cls in (Supplier, Category, Product, Employee, Customer, Transaction)
}
