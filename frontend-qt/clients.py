import sqlite3
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QLabel, QLineEdit, QListWidget, QListWidgetItem,
    QMessageBox, QPushButton, QVBoxLayout, QWidget)
from database import Database
from api_client import ApiClient
from sync import upload

class ClientsPanel(QWidget):
    def __init__(self, window, database=None):
        super().__init__()
        self.window, self.db = window, database or Database()
        self.setFixedWidth(230)
        self.search = QLineEdit(placeholderText="Search name or phone")
        self.list = QListWidget()
        self.name = QLineEdit(placeholderText="Client name")
        self.phone = QLineEdit(placeholderText="Phone")
        self.dates = QComboBox()
        save = QPushButton("Save measurements")
        load = QPushButton("Load measurements")
        edit = QPushButton("Update name / phone")
        delete = QPushButton("Delete client")
        layout = QVBoxLayout(self)
        for widget in (QLabel("Clients"), self.search, self.list, self.name, self.phone, save,
                       QLabel("Measurement history"), self.dates, load, edit, delete):
            layout.addWidget(widget)
        self.search.textChanged.connect(self.refresh)
        self.list.currentItemChanged.connect(self.select)
        save.clicked.connect(self.save)
        load.clicked.connect(self.load)
        if isinstance(self.db, ApiClient):
            send = QPushButton("Upload offline clients")
            send.clicked.connect(self.upload)
            layout.addWidget(send)
        edit.clicked.connect(self.edit)
        delete.clicked.connect(self.delete)
        self.refresh()

    def refresh(self):
        self.list.clear()
        self.dates.clear()
        try:
            rows = self.db.search(self.search.text().strip())
        except OSError as error:
            QMessageBox.warning(self, "Server not reachable", str(error))
            return
        for client_id, name, phone in rows:
            item = QListWidgetItem(f"{name}  {phone}")
            item.setData(Qt.UserRole, (client_id, name, phone))
            self.list.addItem(item)

    def select(self, item):
        self.dates.clear()
        if item:
            client_id, name, phone = item.data(Qt.UserRole)
            self.name.setText(name)
            self.phone.setText(phone)
            for date, data in self.db.history(client_id):
                self.dates.addItem(date, data)

    def save(self):
        name = self.name.text().strip()
        if not name:
            QMessageBox.warning(self, "Name needed", "Enter the client's name first.")
            return
        m = self.window.measurements()
        if m is None:
            return
        client_id = self.db.save(name, self.phone.text().strip(), m.model_dump())
        self.search.clear()
        self.refresh()
        for row in range(self.list.count()):
            if self.list.item(row).data(Qt.UserRole)[0] == client_id:
                self.list.setCurrentRow(row)

    def load(self):
        data = self.dates.currentData()
        if not data:
            QMessageBox.information(self, "Nothing to load", "Select a client first.")
            return
        for key, value in data.items():
            if key in self.window.boxes:
                self.window.boxes[key].setValue(value)
        self.window.draw()

    def selected(self):
        item = self.list.currentItem()
        if not item:
            QMessageBox.information(self, "No client", "Select a client first.")
            return None
        return item.data(Qt.UserRole)

    def edit(self):
        client, name = self.selected(), self.name.text().strip()
        if client and name:
            try:
                self.db.update(client[0], name, self.phone.text().strip())
            except sqlite3.IntegrityError:
                QMessageBox.warning(self, "Already exists", "Another client has that name and phone.")
                return
            self.refresh()

    def delete(self):
        client = self.selected()
        if client and QMessageBox.question(self, "Delete client",
                f"Delete {client[1]} and all their measurements?") == QMessageBox.Yes:
            self.db.delete(client[0])
            self.name.clear()
            self.phone.clear()
            self.refresh()

    def upload(self):
        try:
            sent = upload(Database(), self.db)
        except OSError as error:
            QMessageBox.warning(self, "Upload stopped", f"{error}\nIt is safe to try again.")
            return
        self.refresh()
        QMessageBox.information(self, "Upload finished", f"{sent} measurement record(s) uploaded.")
