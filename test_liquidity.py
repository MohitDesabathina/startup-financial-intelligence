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





