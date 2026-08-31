from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from miaow_ops.models import ListingMetric, OpsTask
from miaow_ops.repository import TaskRepository
from miaow_ops.services import dashboard_summary, evaluate_risks, export_metrics, import_metrics


class MainWindow(QMainWindow):
    def __init__(self, metrics: list[ListingMetric], repository: TaskRepository) -> None:
        super().__init__()
        self.metrics = metrics
        self.repository = repository
        self.setWindowTitle("Miaow Ops — Amazon Operations Manager")
        self.resize(1180, 720)
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        self._build_dashboard()
        self._build_listings()
        self._build_tasks()
        self._build_risks()
        self.statusBar().showMessage("Ready · Demo data is loaded locally")

    @staticmethod
    def _table(headers: list[str]) -> QTableWidget:
        table = QTableWidget(0, len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.horizontalHeader().setStretchLastSection(True)
        table.setAlternatingRowColors(True)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        return table

    def _build_dashboard(self) -> None:
        page, layout = QWidget(), QVBoxLayout()
        title = QLabel("Daily operations overview")
        title.setStyleSheet("font-size: 24px; font-weight: 700; margin: 12px 0;")
        cards = QHBoxLayout()
        self.dashboard_labels: dict[str, QLabel] = {}
        for name in ["Sales", "Orders", "Ad spend", "ACOS", "Open risks"]:
            label = QLabel()
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setStyleSheet("background:#172554;color:white;padding:22px;border-radius:8px;font-size:16px;")
            cards.addWidget(label)
            self.dashboard_labels[name] = label
        layout.addWidget(title)
        layout.addLayout(cards)
        layout.addStretch()
        page.setLayout(layout)
        self.tabs.addTab(page, "Dashboard")
        self._refresh_dashboard()

    def _refresh_dashboard(self) -> None:
        summary = dashboard_summary(self.metrics)
        values = {
            "Sales": f"${summary['sales']:,.0f}",
            "Orders": str(summary["orders"]),
            "Ad spend": f"${summary['ad_spend']:,.0f}",
            "ACOS": f"{summary['acos']:.1f}%",
            "Open risks": str(summary["risks"]),
        }
        for name, value in values.items():
            self.dashboard_labels[name].setText(f"{name}\n{value}")

    def _build_listings(self) -> None:
        page, layout, controls = QWidget(), QVBoxLayout(), QHBoxLayout()
        import_button, export_button = QPushButton("Import CSV"), QPushButton("Export CSV")
        import_button.clicked.connect(self._import_csv)
        export_button.clicked.connect(self._export_csv)
        controls.addWidget(import_button); controls.addWidget(export_button); controls.addStretch()
        self.listing_table = self._table(["Store", "ASIN", "SKU", "Title", "Sales", "Ad sales", "ACOS", "Orders", "Inventory"])
        layout.addLayout(controls); layout.addWidget(self.listing_table); page.setLayout(layout)
        self.tabs.addTab(page, "Listings")
        self._refresh_listings()

    def _refresh_listings(self) -> None:
        self.listing_table.setRowCount(0)
        for item in self.metrics:
            row = self.listing_table.rowCount(); self.listing_table.insertRow(row)
            values = [item.store, item.asin, item.sku, item.title, f"${item.sales:,.2f}", f"${item.ad_sales:,.2f}", f"{item.acos:.1f}%", str(item.orders), str(item.inventory)]
            for column, value in enumerate(values): self.listing_table.setItem(row, column, QTableWidgetItem(value))
        self.listing_table.resizeColumnsToContents()

    def _build_tasks(self) -> None:
        page, layout, controls = QWidget(), QVBoxLayout(), QHBoxLayout()
        add_button, done_button = QPushButton("Add task"), QPushButton("Mark complete")
        add_button.clicked.connect(self._add_task); done_button.clicked.connect(self._complete_task)
        controls.addWidget(add_button); controls.addWidget(done_button); controls.addStretch()
        self.task_table = self._table(["ID", "Task", "Owner", "Due", "Priority", "Status"])
        layout.addLayout(controls); layout.addWidget(self.task_table); page.setLayout(layout)
        self.tabs.addTab(page, "Tasks"); self._refresh_tasks()

    def _refresh_tasks(self) -> None:
        self.task_table.setRowCount(0)
        for task in self.repository.list():
            row = self.task_table.rowCount(); self.task_table.insertRow(row)
            for column, value in enumerate([task.id, task.title, task.owner, task.due_date, task.priority, task.status]):
                self.task_table.setItem(row, column, QTableWidgetItem(str(value)))

    def _build_risks(self) -> None:
        page, layout = QWidget(), QVBoxLayout()
        self.risk_table = self._table(["Severity", "Store", "SKU", "Reason", "Recommendation"])
        layout.addWidget(self.risk_table); page.setLayout(layout); self.tabs.addTab(page, "Risk alerts")
        self._refresh_risks()

    def _refresh_risks(self) -> None:
        self.risk_table.setRowCount(0)
        for alert in evaluate_risks(self.metrics):
            row = self.risk_table.rowCount(); self.risk_table.insertRow(row)
            for column, value in enumerate([alert.severity, alert.store, alert.sku, alert.reason, alert.recommendation]):
                self.risk_table.setItem(row, column, QTableWidgetItem(value))

    def _import_csv(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Import metrics", "", "CSV files (*.csv)")
        if not path: return
        try: self.metrics = import_metrics(path)
        except (OSError, ValueError) as error:
            QMessageBox.critical(self, "Import failed", str(error)); return
        self._refresh_dashboard()
        self._refresh_listings()
        self._refresh_risks()
        self.statusBar().showMessage(f"Imported {len(self.metrics)} rows")

    def _export_csv(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Export metrics", "miaow-ops-export.csv", "CSV files (*.csv)")
        if path:
            export_metrics(path, self.metrics); self.statusBar().showMessage(f"Exported to {Path(path).name}")

    def _add_task(self) -> None:
        title, accepted = QInputDialog.getText(self, "Add task", "Task title")
        if accepted and title.strip():
            self.repository.add(OpsTask(None, title.strip(), "Unassigned", "Not set")); self._refresh_tasks()

    def _complete_task(self) -> None:
        row = self.task_table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select a task", "Select a task to mark complete."); return
        self.repository.set_status(int(self.task_table.item(row, 0).text()), "Done"); self._refresh_tasks()
