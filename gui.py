
import sqlite3
import sys
from datetime import date

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QFormLayout, QLabel, QPushButton, QLineEdit, QTableWidget,
    QTableWidgetItem, QMessageBox, QDialog, QDialogButtonBox,
    QComboBox, QSpinBox, QDoubleSpinBox, QHeaderView,
    QStackedWidget, QFrame, QAbstractItemView
)

from database import Database
from models import MODELS


STYLE = """
QWidget {
    font-family: Segoe UI;
    font-size: 10pt;
    color: #263445;
    background: #f3f5f8;
}
QFrame#Sidebar {
    background: #834333;
}
QLabel#Brand {
    color: white;
    font-size: 20pt;
    font-weight: bold;
}
QPushButton#Nav {
    background: transparent;
    color: white;
    text-align: left;
    padding: 12px;
    border-radius: 6px;
}
QPushButton#Nav:hover, QPushButton#Nav:checked {
    background: #304b65;
}
QLabel#Title {
    font-size: 22pt;
    font-weight: bold;
    color: #172536;
}
QFrame#Card {
    background: white;
    border: 1px solid #dce2e8;
    border-radius: 10px;
}
QLabel#Number {
    font-size: 22pt;
    font-weight: bold;
    color: #2463a6;
}
QPushButton {
    background: #2463a6;
    color: white;
    padding: 9px 14px;
    border: none;
    border-radius: 5px;
}
QPushButton:hover {
    background: #194f89;
}
QPushButton#Secondary {
    background: #e4eaf0;
    color: #263445;
}
QPushButton#Delete {
    background: #bd3939;
}
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
    background: white;
    border: 1px solid #cbd4df;
    border-radius: 5px;
    padding: 7px;
}
QTableWidget {
    background: white;
    border: 1px solid #dce2e8;
    gridline-color: #e8edf2;
    selection-background-color: #d5e7fa;
    selection-color: #172536;
}
QHeaderView::section {
    background: #e8edf2;
    padding: 9px;
    border: none;
    font-weight: bold;
}
QFrame#Sidebar QLabel, QFrame#Card QLabel {
    background: transparent;
}
"""


def format_value(record, key):
    value = record.get(key, "")
    if key in ("price", "unit_price", "total"):
        return f"₱{float(value):,.2f}"
    return str(value)


class RecordDialog(QDialog):

    def __init__(self, db, table, parent=None, record=None):
        super().__init__(parent)

        self.db = db
        self.model = MODELS[table]
        self.record = record

        self.setWindowTitle(
            f"{'Edit' if record else 'Add'} {self.model.title}"
        )
        self.setMinimumWidth(420)

        layout = QVBoxLayout(self)
        heading = QLabel(self.windowTitle())
        heading.setStyleSheet("font-size:17pt;font-weight:bold;")
        layout.addWidget(heading)

        form = QFormLayout()
        self.inputs = {}

        for key, label, kind, required in self.model.fields:

            current = record.get(key) if record else None

            widget = self.create_input(key, kind, current)

            self.inputs[key] = widget

            form.addRow(
                label + (" *" if required else ""),
                widget
            )

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save |
            QDialogButtonBox.StandardButton.Cancel
        )

        buttons.accepted.connect(self.save)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

    def create_input(self, key, kind, current):

        if kind.startswith("fk:"):

            parent_table = kind[3:]

            combo = QComboBox()

            # Polymorphism: each class decides what display_name() returns.
            for row in self.db.all(parent_table):
                combo.addItem(
                    f"#{row.record_id} - {row.display_name()}",
                    row.record_id
                )

            if current is not None:
                index = combo.findData(current)
                if index >= 0:
                    combo.setCurrentIndex(index)

            return combo

        if kind in ("int_pos", "int_nonneg"):

            spin = QSpinBox()
            spin.setRange(
                1 if kind == "int_pos" else 0,
                100000000
            )
            spin.setValue(
                int(current) if current is not None
                else (1 if kind == "int_pos" else 0)
            )
            return spin

        if kind == "money":

            spin = QDoubleSpinBox()
            spin.setRange(0.01, 100000000)
            spin.setDecimals(2)
            spin.setPrefix("₱ ")
            spin.setValue(float(current) if current else 1.00)
            return spin

        line = QLineEdit(
            "" if current is None else str(current)
        )

        if kind == "date" and not current:
            line.setText(date.today().isoformat())
            line.setPlaceholderText("YYYY-MM-DD")

        if kind == "email":
            line.setPlaceholderText("name@example.com")

        return line

    def save(self):
        """Validate and store the input. The dialog stays open on any error."""
        values = {}
        for key, widget in self.inputs.items():
            if isinstance(widget, QComboBox):
                values[key] = widget.currentData()
            elif isinstance(widget, (QSpinBox, QDoubleSpinBox)):
                values[key] = widget.value()
            else:
                values[key] = widget.text()

        try:
            if self.record:
                self.db.update(self.model(values, self.record.record_id))
            else:
                self.db.add(self.model(values))
            self.accept()

        except ValueError as error:
            QMessageBox.warning(self, "Invalid Input", str(error))

        except sqlite3.Error as error:
            QMessageBox.critical(self, "Database Error", str(error))


class MainWindow(QMainWindow):

    def __init__(self):

        super().__init__()

        self.setWindowTitle(
            "LeMarcs Bar Management System"
        )
        self.resize(1250, 750)

        self.db = Database()

        root = QWidget()
        self.setCentralWidget(root)

        main_layout = QHBoxLayout(root)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # SIDEBAR

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(220)

        side_layout = QVBoxLayout(sidebar)

        brand = QLabel("LeMarcs")
        brand.setObjectName("Brand")
        side_layout.addWidget(brand)

        subtitle = QLabel("BAR MANAGEMENT")
        subtitle.setStyleSheet("color:#aebdca;")
        side_layout.addWidget(subtitle)

        self.navigation = {}

        for table in MODELS:

            button = QPushButton(MODELS[table].plural)
            button.setObjectName("Nav")
            button.setCheckable(True)

            button.clicked.connect(
                lambda checked=False, t=table: self.open_table(t)
            )

            side_layout.addWidget(button)
            self.navigation[table] = button

        side_layout.addStretch()

        dashboard_button = QPushButton("Dashboard")
        dashboard_button.setObjectName("Nav")
        dashboard_button.clicked.connect(self.open_dashboard)
        side_layout.insertWidget(2, dashboard_button)

        main_layout.addWidget(sidebar)

        # MAIN CONTENT

        self.pages = QStackedWidget()
        main_layout.addWidget(self.pages, 1)

        self.dashboard = self.create_dashboard()
        self.pages.addWidget(self.dashboard)

        self.table_pages = {}

        for table in MODELS:
            page = self.create_table_page(table)
            self.table_pages[table] = page
            self.pages.addWidget(page)

        self.open_dashboard()

    def create_dashboard(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 25, 30, 25)

        title = QLabel("Dashboard")
        title.setObjectName("Title")
        layout.addWidget(title)

        description = QLabel(
            "Overview of your bar operations and inventory."
        )
        layout.addWidget(description)

        cards = QHBoxLayout()
        self.statistics = {}

        for key in [
            "products",
            "suppliers",
            "customers",
            "transactions"
        ]:

            card = QFrame()
            card.setObjectName("Card")

            card_layout = QVBoxLayout(card)

            number = QLabel("0")
            number.setObjectName("Number")

            caption = QLabel(MODELS[key].plural)

            card_layout.addWidget(number)
            card_layout.addWidget(caption)

            cards.addWidget(card)
            self.statistics[key] = number

        layout.addLayout(cards)

        summary = QFrame()
        summary.setObjectName("Card")

        summary_layout = QVBoxLayout(summary)

        summary_title = QLabel("Sales Summary")
        summary_title.setStyleSheet(
            "font-size:16pt;font-weight:bold;"
        )

        self.sales_count = QLabel()
        self.sales_total = QLabel()

        summary_layout.addWidget(summary_title)
        summary_layout.addWidget(self.sales_count)
        summary_layout.addWidget(self.sales_total)

        layout.addWidget(summary)
        layout.addStretch()

        return page

    def create_table_page(self, table):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(25, 25, 25, 25)

        header = QHBoxLayout()

        title = QLabel(MODELS[table].plural)
        title.setObjectName("Title")

        add_button = QPushButton("+ Add Record")
        add_button.clicked.connect(
            lambda checked=False, t=table: self.add_record(t)
        )

        header.addWidget(title)
        header.addStretch()
        header.addWidget(add_button)

        layout.addLayout(header)

        search = QLineEdit()
        search.setPlaceholderText("Search records...")
        search.textChanged.connect(
            lambda text, t=table: self.search_records(t, text)
        )

        layout.addWidget(search)

        widget = QTableWidget()
        widget.setAlternatingRowColors(True)

        widget.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        widget.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        widget.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        widget.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )
        widget.horizontalHeader().setStretchLastSection(True)

        layout.addWidget(widget)

        actions = QHBoxLayout()

        edit_button = QPushButton("Edit Selected")
        edit_button.setObjectName("Secondary")
        edit_button.clicked.connect(
            lambda checked=False, t=table: self.edit_record(t)
        )

        delete_button = QPushButton("Delete Selected")
        delete_button.setObjectName("Delete")
        delete_button.clicked.connect(
            lambda checked=False, t=table: self.delete_record(t)
        )

        actions.addWidget(edit_button)
        actions.addWidget(delete_button)
        actions.addStretch()

        layout.addLayout(actions)

        page.table = widget
        page.search = search

        return page

    def open_dashboard(self):

        self.pages.setCurrentWidget(self.dashboard)

        for button in self.navigation.values():
            button.setChecked(False)

        self.refresh_dashboard()

    def open_table(self, table):

        self.pages.setCurrentWidget(
            self.table_pages[table]
        )

        for name, button in self.navigation.items():
            button.setChecked(name == table)

        self.refresh_table(table)

    def refresh_dashboard(self):

        for key, label in self.statistics.items():
            label.setText(str(self.db.count(key)))

        total = self.db.total_sales()

        self.sales_count.setText(
            f"Transactions recorded: {self.db.count('transactions')}"
        )

        self.sales_total.setText(
            f"Total sales value: ₱{total:,.2f}"
        )

    def refresh_table(self, table):

        page = self.table_pages[table]
        widget = page.table

        model = MODELS[table]
        columns = [model.id_field] + [field[0] for field in model.fields]

        if table == "transactions":
            columns += ["unit_price", "total"]

        widget.clear()
        widget.setColumnCount(len(columns))

        widget.setHorizontalHeaderLabels([
            column.replace("_", " ").title()
            for column in columns
        ])

        records = self.db.rows(table)
        widget.setRowCount(len(records))

        for row_index, record in enumerate(records):

            for col_index, key in enumerate(columns):

                item = QTableWidgetItem(format_value(record, key))

                if col_index == 0:
                    # Remember the real ID, so selection never relies on row order.
                    item.setData(Qt.ItemDataRole.UserRole, record[key])

                item.setFlags(
                    item.flags() &
                    ~Qt.ItemFlag.ItemIsEditable
                )

                widget.setItem(
                    row_index,
                    col_index,
                    item
                )

        self.search_records(
            table,
            page.search.text()
        )

        self.refresh_dashboard()

    def search_records(self, table, text):

        widget = self.table_pages[table].table
        query = text.casefold().strip()

        for row in range(widget.rowCount()):

            found = False

            for col in range(widget.columnCount()):

                item = widget.item(row, col)

                if item and query in item.text().casefold():
                    found = True
                    break

            widget.setRowHidden(
                row,
                bool(query) and not found
            )

        # Never leave a hidden row selected for Edit or Delete.
        selected = widget.selectionModel().selectedRows()
        if selected and widget.isRowHidden(selected[0].row()):
            widget.clearSelection()

    def selected_record(self, table):

        widget = self.table_pages[table].table
        selected = widget.selectionModel().selectedRows()

        if not selected:
            QMessageBox.information(
                self,
                "Select Record",
                "Please select a record first."
            )
            return None

        item = widget.item(selected[0].row(), 0)
        return self.db.get(table, item.data(Qt.ItemDataRole.UserRole))

    def add_record(self, table):

        dialog = RecordDialog(self.db, table, self)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh_table(table)
            QMessageBox.information(
                self, "Success", "Record added successfully."
            )

    def edit_record(self, table):

        record = self.selected_record(table)

        if record is None:
            return

        dialog = RecordDialog(self.db, table, self, record)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh_table(table)
            QMessageBox.information(
                self, "Success", "Record updated successfully."
            )

    def delete_record(self, table):

        record = self.selected_record(table)

        if record is None:
            return

        answer = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Delete #{record.record_id} - {record.display_name()}?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            self.db.delete(table, record.record_id)
            self.refresh_table(table)

        except ValueError as error:
            QMessageBox.warning(self, "Cannot Delete", str(error))

        except sqlite3.Error as error:
            QMessageBox.critical(self, "Database Error", str(error))

    def closeEvent(self, event):
        self.db.close()
        super().closeEvent(event)


def main():

    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)

    try:
        window = MainWindow()
    except (sqlite3.Error, OSError, ValueError, KeyError) as error:
        QMessageBox.critical(None, "Startup Error", str(error))
        sys.exit(1)

    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
