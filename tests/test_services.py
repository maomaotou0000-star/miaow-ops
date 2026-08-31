import pytest

from miaow_ops.models import ListingMetric
from miaow_ops.services import dashboard_summary, evaluate_risks, export_metrics, import_metrics


def metric(**overrides):
    values = {
        "store": "store",
        "asin": "asin",
        "sku": "sku",
        "title": "title",
        "sales": 100,
        "ad_sales": 50,
        "ad_spend": 10,
        "orders": 4,
        "inventory": 30,
    }
    values.update(overrides)
    return ListingMetric(**values)


def test_dashboard_summary_uses_weighted_acos():
    summary = dashboard_summary([metric(ad_sales=100, ad_spend=20), metric(ad_sales=50, ad_spend=20)])
    assert summary["sales"] == 200
    assert summary["orders"] == 8
    assert summary["acos"] == pytest.approx(40 / 150 * 100)


def test_risks_detect_operational_thresholds():
    alerts = evaluate_risks([metric(inventory=5, sales=100, ad_sales=60, ad_spend=30)])
    assert [(alert.severity, alert.reason) for alert in alerts] == [
        ("High", "Low inventory: 5 units"),
        ("High", "ACOS is 50.0%"),
        ("Medium", "Ad sales ratio is 60.0%"),
    ]


def test_csv_round_trip(tmp_path):
    expected = [metric(title="Café filter")]
    path = tmp_path / "metrics.csv"
    export_metrics(path, expected)
    assert import_metrics(path) == expected


def test_csv_rejects_missing_columns(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("store,sku\nshop,sku-1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Missing CSV columns"):
        import_metrics(path)
