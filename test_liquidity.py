"""Independent identities and adverse boundary cases for the synthetic forecast."""
from fractions import Fraction
from random import Random

from simulation import Config, forecast


def trial(**values):
    return Config(key="1"*32, **values)


def test_round_once_instead_of_retaining_small_cohorts_forever():
    rows = forecast(trial(new=1, churn=10))["months"]
    assert rows[6]["cohort_sales"][0] == 9000
    assert rows[7]["cohort_sales"][0] == 0
    assert rows[-1]["customers"] == 7
    assert forecast(trial(new=1, churn=50))["months"][1]["customers"] == 2


def test_bridge_gap_not_hidden_by_eventual_injection():
    result = forecast(trial(new=0, payroll=110000, round=4000000))
    base = result["liquidity"]
    assert base["exhausted"] == 3
    assert base["closingCash"] > 0
    assert base["preFundingGap"] == -result["months"][2]["cash"] == base["shortfall"]
    delayed = result["stress"][0]
    assert delayed["fundingMonth"] == 7
    assert delayed["closingCash"] == base["closingCash"]
    assert delayed["preFundingGap"] > base["preFundingGap"]
    for row, stressed in zip(result["months"], delayed["cash"]):
        assert stressed == row["cash"] - (400000000 if 4 <= row["month"] < 7 else 0)


def test_absent_funding_and_extreme_retention():
    result = forecast(trial(new=0, churn=100, round=0))
    assert result["liquidity"]["breakEvenMonth"] is None
    assert result["liquidity"]["preFundingGap"] == result["liquidity"]["shortfall"]
    assert all(s["fundingMonth"] is None and s["churn"] == 100 for s in result["stress"])
    assert all(s["cash"] == [row["cash"] for row in result["months"]] for s in result["stress"])



