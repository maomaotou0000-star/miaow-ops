from dataclasses import dataclass


@dataclass(slots=True)
class ListingMetric:
    store: str
    asin: str
    sku: str
    title: str
    sales: float
    ad_sales: float
    ad_spend: float
    orders: int
    inventory: int

    @property
    def acos(self) -> float:
        return self.ad_spend / self.ad_sales * 100 if self.ad_sales else 0.0

    @property
    def ad_sales_ratio(self) -> float:
        return self.ad_sales / self.sales * 100 if self.sales else 0.0


@dataclass(slots=True)
class OpsTask:
    id: int | None
    title: str
    owner: str
    due_date: str
    priority: str = "Medium"
    status: str = "Open"


@dataclass(slots=True)
class RiskAlert:
    severity: str
    store: str
    sku: str
    reason: str
    recommendation: str

