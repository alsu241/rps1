from PyQt6.QtSql import QSqlDatabase, QSqlQuery
from PyQt6.QtWidgets import QMessageBox

class DatabaseManager:
    #Класс для управления базой данных библиотеки

    def __init__(self, db_name="library.db"):
        self.db_name = db_name
        self.connection = None

    def create_connection(self):
        #Создание подключения к БД
        self.connection = QSqlDatabase.addDatabase("QSQLITE")
        self.connection.setDatabaseName(self.db_name)

        if not self.connection.open():
            QMessageBox.critical(
                None,
                "Ошибка БД",
                f"Не удалось подключиться к базе данных:\n{self.connection.lastError().text()}"
            )
            return False

        self.create_table()
        return True

    def create_table(self):
        #Создание таблицы books
        query = QSqlQuery()
        query.exec("""
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title VARCHAR(200) NOT NULL,
                author VARCHAR(100) NOT NULL,
                year INTEGER,
                genre VARCHAR(50),
                available BOOLEAN DEFAULT 1
            )
        """)
        query.exec("SELECT COUNT(*) FROM books")
        if query.next() and query.value(0) == 0:
            self.add_sample_books()

    def add_sample_books(self):
        #Добавление тестовых данных
        sample_books = [
            ("Война и мир", "Лев Толстой", 1869, "Роман", 1),
            ("Преступление и наказание", "Фёдор Достоевский", 1866, "Роман", 1),
            ("Мастер и Маргарита", "Михаил Булгаков", 1967, "Роман", 1),
            ("Евгений Онегин", "Александр Пушкин", 1833, "Поэма", 1),
            ("Анна Каренина", "Лев Толстой", 1877, "Роман", 0)
        ]
        query = QSqlQuery()
        for book in sample_books:
            query.prepare("""
                INSERT INTO books (title, author, year, genre, available)
                VALUES (?, ?, ?, ?, ?)
            """)
            for value in book:
                query.addBindValue(value)
            query.exec()

    def add_book(self, title, author, year, genre):
        #Добавление новой книги
        query = QSqlQuery()
        query.prepare("""
            INSERT INTO books (title, author, year, genre, available)
            VALUES (?, ?, ?, ?, 1)
        """)
        query.addBindValue(title)
        query.addBindValue(author)
        query.addBindValue(year)
        query.addBindValue(genre)
        return query.exec()

    def delete_book(self, book_id):
        #Удаление книги по ID
        query = QSqlQuery()
        query.prepare("DELETE FROM books WHERE id = ?")
        query.addBindValue(book_id)
        return query.exec()

    def get_all_books(self):
        #Получение всех книг
        query = QSqlQuery()
        query.exec("SELECT * FROM books")
        return query

    def update_availability(self, book_id, available):
        #Изменение статуса доступности книги
        query = QSqlQuery()
        query.prepare("UPDATE books SET available = ? WHERE id = ?")
        query.addBindValue(1 if available else 0)
        query.addBindValue(book_id)
        return query.exec()
