import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from PySide6.QtWidgets import QApplication
except ImportError:
    pytest.skip("Qt system libraries are unavailable", allow_module_level=True)

from miaow_ops.models import ListingMetric
from miaow_ops.repository import TaskRepository
from miaow_ops.ui import MainWindow


@pytest.fixture(scope="module")
def application():
    app = QApplication.instance() or QApplication([])
    yield app


def test_main_window_smoke_and_dashboard_refresh(application, tmp_path):
    metrics = [ListingMetric("store", "asin", "sku", "title", 100, 50, 10, 4, 30)]
    window = MainWindow(metrics, TaskRepository(tmp_path / "tasks.db"))

    assert window.tabs.count() == 4
    assert window.dashboard_labels["Sales"].text() == "Sales\n$100"

    window.metrics = [ListingMetric("store", "asin", "sku", "title", 250, 100, 25, 8, 5)]
    window._refresh_dashboard()

    assert window.dashboard_labels["Sales"].text() == "Sales\n$250"
    assert window.dashboard_labels["Open risks"].text() == "Open risks\n1"
    window.close()
