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







