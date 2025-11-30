from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem,
    QLineEdit, QLabel, QMessageBox, QDialog,
    QFormLayout, QSpinBox
)
from PyQt6.QtCore import Qt
from database import DatabaseManager

class AddBookDialog(QDialog):
    #Окно для добавления книги

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавить книгу")
        self.setModal(True)
        self.setup_ui()

    def setup_ui(self):
        layout = QFormLayout()
        self.title_input = QLineEdit()
        self.author_input = QLineEdit()
        self.year_input = QSpinBox()
        self.year_input.setRange(1000, 2100)
        self.year_input.setValue(2025)
        self.genre_input = QLineEdit()

        layout.addRow("Название*:", self.title_input)
        layout.addRow("Автор*:", self.author_input)
        layout.addRow("Год издания:", self.year_input)
        layout.addRow("Жанр:", self.genre_input)

        btn_layout = QHBoxLayout()
        save_btn = QPushButton("Сохранить")
        cancel_btn = QPushButton("Отмена")
        save_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)

        layout.addRow(btn_layout)
        self.setLayout(layout)

    def get_book_data(self):
        return {
            'title': self.title_input.text().strip(),
            'author': self.author_input.text().strip(),
            'year': self.year_input.value(),
            'genre': self.genre_input.text().strip()
        }


class MainWindow(QMainWindow):
    #Главное окно приложения

    def __init__(self):
        super().__init__()
        self.db = DatabaseManager()
        self.db.create_connection()
        self.setup_ui()
        self.load_books()

    def setup_ui(self):
        self.setWindowTitle("Система учета книг в библиотеке")
        self.setMinimumSize(900, 600)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        header = QLabel("Библиотека")
        header.setStyleSheet("font-size:24px; font-weight:bold; padding:10px;")
        layout.addWidget(header)

        search_layout = QHBoxLayout()
        search_label = QLabel("Поиск:")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Введите название или автора")
        self.search_input.textChanged.connect(self.search_books)
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Название", "Автор", "Год", "Жанр", "Доступна"]
        )
        self.table.setColumnHidden(0, True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)

        btns = QHBoxLayout()
        add_btn = QPushButton("➕ Добавить книгу")
        add_btn.clicked.connect(self.add_book)
        delete_btn = QPushButton("🗑️ Удалить книгу")
        delete_btn.clicked.connect(self.delete_book)
        toggle_btn = QPushButton("Изменить статус")
        toggle_btn.clicked.connect(self.toggle_availability)
        refresh_btn = QPushButton("Обновить")
        refresh_btn.clicked.connect(self.load_books)
        btns.addWidget(add_btn)
        btns.addWidget(delete_btn)
        btns.addWidget(toggle_btn)
        btns.addWidget(refresh_btn)
        layout.addLayout(btns)

        self.statusBar().showMessage("Готово к работе")

    def load_books(self):
        #Загрузка всех книг
        query = self.db.get_all_books()
        self.table.setRowCount(0)
        row = 0
        while query.next():
            self.table.insertRow(row)
            for col in range(6):
                val = query.value(col)
                if col == 5:
                    val = "Да" if val else "Нет"
                item = QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row, col, item)
            row += 1
        self.table.resizeColumnsToContents()
        self.statusBar().showMessage(f"Загружено книг: {row}")

    def add_book(self):
        dlg = AddBookDialog(self)
        if dlg.exec():
            data = dlg.get_book_data()
            if not data['title'] or not data['author']:
                QMessageBox.warning(self, "Ошибка", "Название и автор обязательны")
                return
            if self.db.add_book(**data):
                QMessageBox.information(self, "Успех", "Книга добавлена")
                self.load_books()
            else:
                QMessageBox.critical(self, "Ошибка", "Не удалось добавить")

    def delete_book(self):
        idx = self.table.currentRow()
        if idx < 0:
            QMessageBox.warning(self, "Внимание", "Выберите книгу")
            return
        book_id = self.table.item(idx, 0).text()
        title = self.table.item(idx, 1).text()
        reply = QMessageBox.question(
            self, "Подтверждение", f"Удалить книгу '{title}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            if self.db.delete_book(book_id):
                QMessageBox.information(self, "Успех", "Книга удалена")
                self.load_books()
            else:
                QMessageBox.critical(self, "Ошибка", "Не удалось удалить")

    def toggle_availability(self):
        idx = self.table.currentRow()
        if idx < 0:
            QMessageBox.warning(self, "Внимание", "Выберите книгу")
            return
        book_id = self.table.item(idx, 0).text()
        status = self.table.item(idx, 5).text()
        new_status = status == "Нет"
        if self.db.update_availability(book_id, new_status):
            self.load_books()
            self.statusBar().showMessage(
                f"Книга теперь {'доступна' if new_status else 'недоступна'}"
            )

    def search_books(self):
        #Поиск без учета регистра
        text = self.search_input.text().strip().lower()
        query = self.db.get_all_books()
        self.table.setRowCount(0)
        row = 0
        while query.next():
            title = str(query.value(1))
            author = str(query.value(2))
            if text in title.lower() or text in author.lower():
                self.table.insertRow(row)
                for col in range(6):
                    val = query.value(col)
                    if col == 5:
                        val = "Да" if val else "Нет"
                    item = QTableWidgetItem(str(val))
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.table.setItem(row, col, item)
                row += 1
        self.table.resizeColumnsToContents()
        self.statusBar().showMessage(f"Поиск: {self.search_input.text().strip()}")
