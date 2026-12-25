import sqlite3
from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (QAbstractItemView, QComboBox, QDateEdit, QDoubleSpinBox, QFormLayout,
    QHBoxLayout, QLineEdit, QMessageBox, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)
from blocks import STYLES
from database import DEFAULT

STATUSES = ["Draft", "Cutting", "Sewing", "Done"]

def number(maximum):
    box = QDoubleSpinBox(decimals=2)
    box.setMaximum(maximum)
    return box

def choice(items):
    box = QComboBox()
    box.addItems(items)
    return box

class TableTab(QWidget):
    """A form and a table over one SQLite table. fields: (column, label, widget)."""
    def __init__(self, table, fields, order="id", path=DEFAULT):
        super().__init__()
        self.table, self.fields, self.order = table, fields, order
        self.db = sqlite3.connect(path)
        columns = ", ".join(column for column, _, _ in fields)
        with self.db:
            self.db.execute(f"CREATE TABLE IF NOT EXISTS {table} (id INTEGER PRIMARY KEY, {columns})")
        form = QFormLayout()
        for _, label, widget in fields:
            form.addRow(label, widget)
        for text, action in (("Add new", self.add), ("Update selected", self.update_row),
                             ("Delete selected", self.delete)):
            button = QPushButton(text)
            button.clicked.connect(action)
            form.addRow(button)
        self.view = QTableWidget(0, len(fields))
        self.view.setHorizontalHeaderLabels([label for _, label, _ in fields])
        self.view.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.view.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.view.setSelectionMode(QAbstractItemView.SingleSelection)
        self.view.horizontalHeader().setStretchLastSection(True)
        self.view.itemSelectionChanged.connect(self.fill)
        layout = QHBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(self.view, 1)
        self.refresh()

    def values(self):
        out = []
        for _, _, w in self.fields:
            if isinstance(w, QDateEdit):
                out.append(w.date().toString(Qt.ISODate))
            elif isinstance(w, QDoubleSpinBox):
                out.append(w.value())
            elif isinstance(w, QComboBox):
                out.append(w.currentText())
            else:
                out.append(w.text().strip())
        return out

    def refresh(self):
        columns = ", ".join(column for column, _, _ in self.fields)
        rows = self.db.execute(f"SELECT id, {columns} FROM {self.table} ORDER BY {self.order}").fetchall()
        self.view.setRowCount(len(rows))
        for r, (row_id, *values) in enumerate(rows):
            for c, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setData(Qt.UserRole, row_id)
                self.view.setItem(r, c, item)
        self.view.clearSelection()

    def selected(self):
        items = self.view.selectedItems()
        return items[0].data(Qt.UserRole) if items else None

    def fill(self):
        if self.selected() is None:
            return
        row = self.view.selectedItems()[0].row()
        for c, (_, _, w) in enumerate(self.fields):
            text = self.view.item(row, c).text()
            if isinstance(w, QDateEdit):
                w.setDate(QDate.fromString(text, Qt.ISODate))
            elif isinstance(w, QDoubleSpinBox):
                w.setValue(float(text))
            elif isinstance(w, QComboBox):
                w.setCurrentText(text)
            else:
                w.setText(text)

    def valid(self):
        if not self.values()[0]:
            QMessageBox.warning(self, "Missing", f"Enter: {self.fields[0][1]}")
            return False
        return True

    def run(self, sql, args):
        with self.db:
            self.db.execute(sql, args)
        self.refresh()

    def add(self):
        if self.valid():
            columns = ", ".join(column for column, _, _ in self.fields)
            marks = ", ".join("?" * len(self.fields))
            self.run(f"INSERT INTO {self.table} ({columns}) VALUES ({marks})", self.values())

    def update_row(self):
        row_id = self.selected()
        if row_id is not None and self.valid():
            sets = ", ".join(f"{column}=?" for column, _, _ in self.fields)
            self.run(f"UPDATE {self.table} SET {sets} WHERE id=?", self.values() + [row_id])

    def delete(self):
        row_id = self.selected()
        if row_id is not None and QMessageBox.question(self, "Delete", "Delete this record?") == QMessageBox.Yes:
            self.run(f"DELETE FROM {self.table} WHERE id=?", (row_id,))

def orders_tab(path=DEFAULT):
    due = QDateEdit(QDate.currentDate().addDays(7), calendarPopup=True, displayFormat="d MMM yyyy")
    return TableTab("orders", [
        ("client", "Client", QLineEdit()), ("phone", "Phone", QLineEdit()),
        ("block", "Block", choice(STYLES)), ("fabric", "Fabric", QLineEdit()),
        ("status", "Status", choice(STATUSES)), ("due", "Due date", due),
        ("price", "Price (USD)", number(100000))], "status='Done', due", path)

def fabrics_tab(path=DEFAULT):
    return TableTab("fabrics", [
        ("name", "Fabric", QLineEdit()), ("colour", "Colour", QLineEdit()),
        ("width_cm", "Width (cm)", number(400)), ("price", "Price per metre (USD)", number(10000)),
        ("stock", "Stock (metres)", number(100000))], "name", path)
