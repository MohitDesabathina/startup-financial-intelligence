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


def test_signed_cash_and_retention_identities():
    rng = Random(2402)
    for _ in range(60):
        c = trial(new=rng.randint(0, 5000), churn=rng.randint(0, 100),
                  price=rng.randint(1, 10000), payroll=rng.randint(0, 1000000),
                  spike=rng.randint(0, 1000000), round=rng.randint(0, 10000000))
        row = forecast(c)
        bridge, stats, months = row["waterfall"], row["liquidity"], row["months"]
        assert sum(v for k,v in bridge.items() if k != "closing") == bridge["closing"]
        assert bridge["closing"] == stats["closingCash"] == months[-1]["cash"]
        assert bridge["capex"] == -2400000 and bridge["principal"] == -4800000
        assert bridge["funding"] == c.round * 100
        assert all(type(v) is int and abs(v) < 2**53 for v in bridge.values())
        retention = Fraction(100-c.churn, 100)
        expected = [int(c.new * retention**age + Fraction(1, 2)) for age in range(24)]
        for i, m in enumerate(months):
            assert m["customers"] == sum(expected[:i+1])
            assert m["revenue"] == m["customers"] * c.price * 100
            prior_ar = months[i-1]["ar"] if i else 0
            assert m["operations"] == prior_ar + m["revenue"] - m["ar"] - m["expenses"] - m["interest"]
        fixed = (c.payroll + 6500 + 1000) * 100 + 2000
        n = stats["breakEvenCustomers"]
        assert (n-1) * c.price * 80 < fixed <= n * c.price * 80
        assert stats["feasible"] == (months[-1]["customers"] >= n)
        for scenario in row["stress"]:
            assert scenario["minimumCash"] == min(scenario["cash"])
            assert scenario["shortfall"] == max(0, -min(scenario["cash"]))
            assert scenario["cash"][scenario["minimumMonth"]-1] == scenario["minimumCash"]

