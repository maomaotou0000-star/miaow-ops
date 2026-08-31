from miaow_ops.models import ListingMetric, OpsTask

SAMPLE_METRICS = [
    ListingMetric(
        "brinkinte-US", "B0MIAOW001", "FILTER-100", "Coffee Filters 100 Count",
        2480, 1120, 392, 128, 42,
    ),
    ListingMetric(
        "brinkinte-US", "B0MIAOW002", "SPOON-SET", "Reusable Coffee Spoon Set",
        1650, 510, 182, 84, 8,
    ),
    ListingMetric(
        "SIUDANGKA-US", "B0MIAOW003", "LINER-200", "Compostable Basket Liners",
        3210, 1510, 620, 152, 116,
    ),
    ListingMetric(
        "SIUDANGKA-US", "B0MIAOW004", "BRUSH-01", "Coffee Machine Cleaning Brush",
        890, 95, 52, 37, 4,
    ),
]

SAMPLE_TASKS = [
    OpsTask(None, "Review high-ACOS campaigns", "Liu Jiahong", "2026-08-28", "High"),
    OpsTask(None, "Replenish SPOON-SET inventory", "Operations", "2026-08-29", "High"),
    OpsTask(None, "Refresh weekly listing report", "Analyst", "2026-08-30", "Medium"),
]
