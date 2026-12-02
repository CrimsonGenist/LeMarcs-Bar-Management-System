import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from database import Database  # noqa: E402
from models import Category, Product, Supplier, Transaction  # noqa: E402


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.db = Database(os.path.join(self.folder.name, "test.db"),
                           os.path.join(ROOT, "bar_data.json"))

    def tearDown(self):
        self.db.close()
        self.folder.cleanup()

    def stock(self, product_id=1):
        return self.db.get("products", product_id).get("quantity_in_stock")

    def sale(self, quantity, record_id=None, product_id=1):
        return Transaction({"customer_id": 1, "employee_id": 3,
                            "product_id": product_id, "quantity": quantity,
                            "payment_method": "Cash"}, record_id)

    def test_crud(self):
        new_id = self.db.add(Category({"category_name": "Wine"}))
        self.assertEqual(self.db.get("categories", new_id).get("category_name"), "Wine")
        self.db.update(Category({"category_name": "Red Wine"}, new_id))
        self.assertEqual(self.db.get("categories", new_id).get("category_name"), "Red Wine")
        self.db.delete("categories", new_id)
        self.assertIsNone(self.db.get("categories", new_id))

    def test_sale_deducts_stock(self):
        before = self.stock()
        self.db.add(self.sale(5))
        self.assertEqual(self.stock(), before - 5)

    def test_oversell_rolls_back(self):
        before, count = self.stock(), self.db.count("transactions")
        with self.assertRaises(ValueError):
            self.db.add(self.sale(before + 1))
        self.assertEqual((self.stock(), self.db.count("transactions")), (before, count))

    def test_sell_exact_stock(self):
        self.db.add(self.sale(self.stock()))
        self.assertEqual(self.stock(), 0)

    def test_edit_and_delete_sale_adjust_stock(self):
        before = self.stock()
        new_id = self.db.add(self.sale(5))
        self.db.update(self.sale(2, new_id))
        self.assertEqual(self.stock(), before - 2)
        self.db.delete("transactions", new_id)
        self.assertEqual(self.stock(), before)

    def test_failed_edit_rolls_back(self):
        new_id = self.db.add(self.sale(5))
        before = self.stock()
        with self.assertRaises(ValueError):
            self.db.update(self.sale(100000, new_id))
        self.assertEqual(self.stock(), before)

    def test_price_change_keeps_old_total(self):
        before = self.db.rows("transactions")[0]["total"]
        values = self.db.get("products", 1).to_dict()
        values["price"] = 200
        self.db.update(Product(values, 1))
        self.assertEqual(self.db.rows("transactions")[0]["total"], before)

    def test_delete_used_supplier_blocked(self):
        with self.assertRaises(ValueError):
            self.db.delete("suppliers", 1)
        self.assertIsNotNone(self.db.get("suppliers", 1))

    def test_duplicate_category(self):
        with self.assertRaises(ValueError):
            self.db.add(Category({"category_name": "beer"}))

    def test_invalid_input(self):
        base = {"supplier_name": "A", "phone": "0321234567", "address": "Cebu"}
        for change in ({"phone": "-------"}, {"email": "abc"}, {"supplier_name": ""}):
            with self.assertRaises(ValueError):
                Supplier({**base, **change})

    def test_unknown_foreign_key(self):
        with self.assertRaises(ValueError):
            self.db.add(self.sale(1, product_id=999))

    def test_data_persists_and_is_not_reseeded(self):
        path = os.path.join(self.folder.name, "test.db")
        self.db.add(Category({"category_name": "Wine"}))
        self.db.close()
        self.db = Database(path, os.path.join(ROOT, "bar_data.json"))
        self.assertEqual(self.db.count("categories"), 3)


if __name__ == "__main__":
    unittest.main()
