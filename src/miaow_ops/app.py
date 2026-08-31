import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from miaow_ops.repository import TaskRepository
from miaow_ops.sample_data import SAMPLE_METRICS, SAMPLE_TASKS
from miaow_ops.ui import MainWindow


def data_directory() -> Path:
    path = Path.home() / ".miaow-ops"
    path.mkdir(parents=True, exist_ok=True)
    return path


def main() -> int:
    application = QApplication(sys.argv)
    application.setApplicationName("Miaow Ops")
    repository = TaskRepository(data_directory() / "miaow_ops.db")
    repository.seed_if_empty(SAMPLE_TASKS)
    window = MainWindow(list(SAMPLE_METRICS), repository)
    window.show()
    return application.exec()

