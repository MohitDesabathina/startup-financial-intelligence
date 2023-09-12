import os,random,sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import pytest
from fastapi.testclient import TestClient
from simulation import Config,forecast
from registry import Registry
from server import app

def case(i=1,**kw):
    return Config(key=f"{i:032x}",**kw)

def test_statements():
    rng=random.Random(24)
    for i in range(150):
        c=case(i,new=rng.randrange(100),churn=rng.randrange(101),payroll=rng.randrange(100000))
        prev=35000000
        for m in forecast(c)["months"]:
            assert m["revenue"]==sum(m["cohort_sales"])
            assert m["cash"]==prev+m["operations"]-m["capex"]+m["funding"]-m["principal"]
            assert m["assets"]==m["equity"]+m["debt"]
            assert m["income"]==m["revenue"]-m["expenses"]-m["interest"]-m["depreciation"]
            prev=m["cash"]






