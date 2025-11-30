import sys
from PyQt6.QtWidgets import QApplication
from main_window import MainWindow


def main():
    #Запуск приложения
    app = QApplication(sys.argv)

    # Установка стиля приложения (на macOS будет использоваться нативный стиль)
    app.setStyle('Fusion')

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == '__main__':
    main()
