import os
from pathlib import Path
from PySide6.QtWidgets import QApplication
from engineer_ai.infrastructure.database import Database
from engineer_ai.ui.main_window import MainWindow


def data_dir() -> Path:
    base = Path(os.environ.get("LOCALAPPDATA", Path.home()))
    return base / "ENGINEER_AI"


def main():
    app = QApplication([])
    app.setApplicationName("ENGINEER AI")
    db = Database(data_dir() / "engineer_ai.sqlite3")
    window = MainWindow(db)
    window.show()
    app.exec()


if __name__ == "__main__":
    main()
