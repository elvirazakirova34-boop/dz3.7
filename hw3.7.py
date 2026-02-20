import sys
import sqlite3
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QLineEdit, QSpinBox, QComboBox,
    QPushButton, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QHBoxLayout, QMessageBox,
    QCheckBox, QStatusBar
)
from PyQt6.QtCore import Qt


class ShoppingListApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Список покупок")
        self.resize(750, 450)

        self.conn = sqlite3.connect("shopping.db")
        self.cursor = self.conn.cursor()
        self.create_table()

        self.init_ui()
        self.load_data()
        self.update_status_bar()


    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        self.name_input = QLineEdit()
        self.qty_input = QSpinBox()
        self.qty_input.setRange(1, 69)
        self.qty_input.setValue(1)

        self.category_box = QComboBox()
        self.category_box.addItems(["Овощи", "Молочные", "Бытовое", "Другое"])

        self.priority_box = QComboBox()
        self.priority_box.addItems(["Низкий", "Средний", "Высокий"])

        self.add_btn = QPushButton("Добавить")
        self.update_btn = QPushButton("Обновить")
        self.delete_btn = QPushButton("Удалить")
        self.toggle_btn = QPushButton("Отметить купленным")

        self.add_btn.clicked.connect(self.add_item)
        self.update_btn.clicked.connect(self.update_item)
        self.delete_btn.clicked.connect(self.delete_item)
        self.toggle_btn.clicked.connect(self.toggle_bought)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(
            ["Название", "Кол-во", "Категория", "Приоритет", "Куплено"]
        )
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        input_layout = QHBoxLayout()
        input_layout.addWidget(self.name_input)
        input_layout.addWidget(self.qty_input)
        input_layout.addWidget(self.category_box)
        input_layout.addWidget(self.priority_box)

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.update_btn)
        btn_layout.addWidget(self.delete_btn)
        btn_layout.addWidget(self.toggle_btn)

        main_layout = QVBoxLayout()
        main_layout.addLayout(input_layout)
        main_layout.addLayout(btn_layout)
        main_layout.addWidget(self.table)

        central.setLayout(main_layout)

        self.status = QStatusBar()
        self.setStatusBar(self.status)

    def create_table(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                qty INT,
                category TEXT,
                priority TEXT,
                bought INT DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        self.conn.commit()

    def add_item(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Ошибка", "Поле «Название» не может быть пустым")
            return

        self.cursor.execute(
            "INSERT INTO items (name, qty, category, priority) VALUES (?, ?, ?, ?)",
            (
                name,
                self.qty_input.value(),
                self.category_box.currentText(),
                self.priority_box.currentText()
            )
        )
        self.conn.commit()
        self.load_data()
        self.update_status_bar()
        self.name_input.clear()

    def load_data(self):
        self.table.setRowCount(0)
        self.cursor.execute("SELECT id, name, qty, category, priority, bought FROM items")
        for row_idx, row in enumerate(self.cursor.fetchall()):
            self.table.insertRow(row_idx)
            for col in range(4):
                self.table.setItem(row_idx, col, QTableWidgetItem(str(row[col + 1])))

            checkbox = QCheckBox()
            checkbox.setChecked(bool(row[5]))
            checkbox.setEnabled(False)
            self.table.setCellWidget(row_idx, 4, checkbox)

            self.table.setRowHeight(row_idx, 30)

    def get_selected_id(self):
        row = self.table.currentRow()
        if row == -1:
            return None
        name = self.table.item(row, 0).text()
        self.cursor.execute("SELECT id FROM items WHERE name = ? ORDER BY id DESC LIMIT 1", (name,))
        return self.cursor.fetchone()[0]

    def update_item(self):
        item_id = self.get_selected_id()
        if not item_id:
            return

        self.cursor.execute("""
            UPDATE items
            SET name=?, qty=?, category=?, priority=?
            WHERE id=?
        """, (
            self.name_input.text(),
            self.qty_input.value(),
            self.category_box.currentText(),
            self.priority_box.currentText(),
            item_id
        ))
        self.conn.commit()
        self.load_data()
        self.update_status_bar()

    def delete_item(self):
        item_id = self.get_selected_id()
        if not item_id:
            return

        self.cursor.execute("DELETE FROM items WHERE id=?", (item_id,))
        self.conn.commit()
        self.load_data()
        self.update_status_bar()

    def toggle_bought(self):
        item_id = self.get_selected_id()
        if not item_id:
            return

        self.cursor.execute(
            "UPDATE items SET bought = NOT bought WHERE id=?",
            (item_id,)
        )
        self.conn.commit()
        self.load_data()
        self.update_status_bar()

    def update_status_bar(self):
        self.cursor.execute("SELECT COUNT(*) FROM items")
        total = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT COUNT(*) FROM items WHERE bought=1")
        bought = self.cursor.fetchone()[0]

        self.status.showMessage(f"Всего: {total} | Куплено: {bought} | Осталось: {total - bought}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ShoppingListApp()
    window.show()
    sys.exit(app.exec())
