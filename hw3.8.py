import sys
import psycopg2
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton,
    QListWidget, QLabel,
    QMessageBox
)


class NotesApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Заметки (PostgreSQL)")
        self.resize(500, 400)

        self.connect_db()
        self.create_table()
        self.init_ui()
        self.load_notes()



    def connect_db(self):
        self.conn = psycopg2.connect(
            host="localhost",
            database="postgres",
            user="postgres",
            password="elvira05",
            port="5432"
        )
        self.cursor = self.conn.cursor()


    def create_table(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id SERIAL PRIMARY KEY,
                text VARCHAR(255) NOT NULL
            );
        """)
        self.conn.commit()



    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Введите заметку...")

        self.add_btn = QPushButton("Добавить")
        self.delete_btn = QPushButton("Удалить")

        self.list_widget = QListWidget()
        self.counter_label = QLabel("Заметок: 0")

        self.add_btn.clicked.connect(self.add_note)
        self.delete_btn.clicked.connect(self.delete_note)

        layout = QVBoxLayout()

        layout.addWidget(self.input_field)

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.delete_btn)

        layout.addLayout(btn_layout)
        layout.addWidget(self.list_widget)
        layout.addWidget(self.counter_label)

        central.setLayout(layout)



    def load_notes(self):
        self.list_widget.clear()

        self.cursor.execute("SELECT id, text FROM notes ORDER BY id;")
        notes = self.cursor.fetchall()

        for note in notes:
            self.list_widget.addItem(f"{note[0]} | {note[1]}")

        self.update_counter()


    def add_note(self):
        text = self.input_field.text().strip()

        if not text:
            QMessageBox.warning(self, "Ошибка", "Поле не может быть пустым!")
            return

        self.cursor.execute(
            "INSERT INTO notes (text) VALUES (%s);",
            (text,)
        )
        self.conn.commit()

        self.input_field.clear()
        self.load_notes()


    def delete_note(self):
        selected_item = self.list_widget.currentItem()

        if not selected_item:
            return

        note_text = selected_item.text()
        note_id = note_text.split("|")[0].strip()

        self.cursor.execute(
            "DELETE FROM notes WHERE id = %s;",
            (note_id,)
        )
        self.conn.commit()

        self.load_notes()


    def update_counter(self):
        self.cursor.execute("SELECT COUNT(*) FROM notes;")
        count = self.cursor.fetchone()[0]
        self.counter_label.setText(f"Заметок: {count}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = NotesApp()
    window.show()
    sys.exit(app.exec())
