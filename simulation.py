from statistics import median
from pydantic import BaseModel, ConfigDict, Field


class Config(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    key: str = Field(pattern=r"^[a-f0-9]{32}$")
    name: str = Field(default="Base", pattern=r"^[A-Za-z0-9 -]{1,32}$")
    new: int = Field(default=40, ge=0, le=5000)
    churn: int = Field(default=4, ge=0, le=100)
    price: int = Field(default=90, ge=1, le=10000)
    payroll: int = Field(default=42000, ge=0, le=1000000)
    round: int = Field(default=200000, ge=0, le=10000000)
    valuation: int = Field(default=1800000, ge=10000, le=100000000)
    spike: int = Field(default=25000, ge=0, le=1000000)


HORIZON = 24
OPENING_CASH = 35_000_000
OVERHEAD = 650_000
FUNDING_MONTH = 4


def _survivors(acquired: int, churn: int) -> list[int]:
    """Expected survivors at each cohort age. Round only the published counts."""
    numerator, denominator = acquired, 1
    counts = []
    for _ in range(HORIZON):
        counts.append((2 * numerator + denominator) // (2 * denominator))
        numerator *= 100 - churn
        denominator *= 100
    return counts


def _statements(c: Config, acquired: int, churn: int, funding_month: int) -> list[dict]:
    cash, debt, equipment, ar = OPENING_CASH, 5_000_000, 0, 0
    capital, retained = cash - debt, 0
    months, costs = [], []
    schedule = _survivors(acquired, churn)
    for m in range(1, HORIZON + 1):
        customers = schedule[:m][::-1]
        cohort_sales = [n * c.price * 100 for n in customers]
        revenue = sum(cohort_sales)
        expenses = 100 * (c.payroll + (c.spike if m == 6 else 0)) + OVERHEAD + revenue // 5
        anomaly = len(costs) >= 3 and expenses * 100 > median(costs[-3:]) * 135
        costs.append(expenses)
        capex = 1_200_000 if m in (1, 13) else 0
        depreciation = min(equipment + capex, 100_000)
        equipment += capex - depreciation
        interest = (debt + 100) // 200
        income = revenue - expenses - interest - depreciation
        retained += income
        ending_ar = revenue // 4
        operations = income + depreciation + ar - ending_ar
        ar = ending_ar
        funding = c.round * 100 if m == funding_month else 0
        principal = min(debt, 200_000)
        debt -= principal
        capital += funding
        net_change = operations - capex + funding - principal
        opening = cash
        cash += net_change
        assets = cash + equipment + ar
        equity = retained + capital
        if assets != debt + equity or cash != opening + net_change:
            raise ArithmeticError("Statement imbalance")
        months.append(dict(month=m, opening=opening, revenue=revenue, expenses=expenses,
            interest=interest, depreciation=depreciation, income=income, operations=operations,
            capex=capex, funding=funding, principal=principal, cash=cash, equipment=equipment,
            ar=ar, debt=debt, capital=capital, retained=retained, assets=assets, equity=equity,
            burn=capex-operations, cohort_sales=cohort_sales, customers=sum(customers), anomaly=anomaly))
    return months


def _liquidity(c: Config, months: list[dict]) -> dict:
    trough = min(months, key=lambda m: m["cash"])
    before = []
    for row in months:
        if row["funding"]:
            break
        before.append(row["cash"])
    end = months[-1]
    fixed = c.payroll * 100 + OVERHEAD + end["interest"] + end["depreciation"]
    contribution = c.price * 80  # USD per subscriber × 100 cents × 80% margin
    threshold = (fixed + contribution - 1) // contribution
    return dict(minimumCash=trough["cash"], minimumMonth=trough["month"],
                shortfall=max(0, -trough["cash"]), preFundingGap=max(0, -min(before, default=0)),
                exhausted=next((r["month"] for r in months if r["cash"] < 0), None),
                breakEvenMonth=next((r["month"] for r in months if r["income"] >= 0), None),
                breakEvenCustomers=threshold, feasible=end["income"] >= 0,
                closingCash=end["cash"])


def _waterfall(months: list[dict]) -> dict:
    flows = {name: sign * sum(row[name] for row in months) for name, sign in (
        ("operations", 1), ("capex", -1), ("funding", 1), ("principal", -1))}
    if OPENING_CASH + sum(flows.values()) != months[-1]["cash"]:
        raise ArithmeticError("Cash bridge imbalance")
    return dict(opening=OPENING_CASH, **flows, closing=months[-1]["cash"])


def forecast(c: Config) -> dict:
    """Compare deterministic sensitivities. Scenarios carry no probabilities."""
    months = _statements(c, c.new, c.churn, FUNDING_MONTH)
    liquidity = _liquidity(c, months)
    fewer = (3 * c.new + 2) // 4
    higher = min(100, c.churn + 5)
    delay = FUNDING_MONTH + 3
    stress = []
    for name, acquired, churn, month in (
        ("Funding +3 months", c.new, c.churn, delay),
        ("Acquisition −25%", fewer, c.churn, FUNDING_MONTH),
        ("Churn +5 pp", c.new, higher, FUNDING_MONTH),
        ("Combined", fewer, higher, delay),
    ):
        rows = _statements(c, acquired, churn, month)
        stress.append(dict(name=name, fundingMonth=month if c.round else None,
                           new=acquired, churn=churn, cash=[r["cash"] for r in rows],
                           **_liquidity(c, rows)))
    fraction = c.round / (c.valuation + c.round)
    return dict(model="runway-24-v2", months=months, exhausted=liquidity["exhausted"],
                cap={"founders": 0.8 * (1-fraction), "employees": 0.2 * (1-fraction),
                     "investor": fraction},
                liquidity=liquidity, waterfall=_waterfall(months), stress=stress)

