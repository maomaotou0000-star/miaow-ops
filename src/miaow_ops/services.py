import csv
from collections.abc import Iterable
from pathlib import Path

from miaow_ops.models import ListingMetric, RiskAlert

CSV_FIELDS = ["store", "asin", "sku", "title", "sales", "ad_sales", "ad_spend", "orders", "inventory"]


def evaluate_risks(metrics: Iterable[ListingMetric]) -> list[RiskAlert]:
    alerts: list[RiskAlert] = []
    for item in metrics:
        if item.inventory <= 10:
            alerts.append(RiskAlert("High", item.store, item.sku, f"Low inventory: {item.inventory} units", "Create a replenishment plan"))
        if item.acos > 35:
            alerts.append(RiskAlert("High", item.store, item.sku, f"ACOS is {item.acos:.1f}%", "Review bids and search terms"))
        if item.ad_sales_ratio > 40:
            alerts.append(RiskAlert("Medium", item.store, item.sku, f"Ad sales ratio is {item.ad_sales_ratio:.1f}%", "Improve organic ranking and listing conversion"))
    rank = {"High": 0, "Medium": 1, "Low": 2}
    return sorted(alerts, key=lambda alert: (rank[alert.severity], alert.store, alert.sku))


def dashboard_summary(metrics: Iterable[ListingMetric]) -> dict[str, float | int]:
    rows = list(metrics)
    sales = sum(item.sales for item in rows)
    spend = sum(item.ad_spend for item in rows)
    ad_sales = sum(item.ad_sales for item in rows)
    return {
        "sales": sales,
        "orders": sum(item.orders for item in rows),
        "ad_spend": spend,
        "acos": spend / ad_sales * 100 if ad_sales else 0.0,
        "risks": len(evaluate_risks(rows)),
    }


def export_metrics(path: str | Path, metrics: Iterable[ListingMetric]) -> None:
    with Path(path).open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for item in metrics:
            writer.writerow({field: getattr(item, field) for field in CSV_FIELDS})


def import_metrics(path: str | Path) -> list[ListingMetric]:
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = set(CSV_FIELDS) - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Missing CSV columns: {', '.join(sorted(missing))}")
        return [
            ListingMetric(
                row["store"], row["asin"], row["sku"], row["title"],
                float(row["sales"]), float(row["ad_sales"]), float(row["ad_spend"]),
                int(row["orders"]), int(row["inventory"]),
            )
            for row in reader
        ]

