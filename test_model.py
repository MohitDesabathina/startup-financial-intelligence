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

def test_round_and_flags():
    base=forecast(case())
    assert base["cap"]["investor"]==pytest.approx(.1)
    assert sum(base["cap"].values())==pytest.approx(1)
    assert base["months"][5]["anomaly"]
    assert base["months"][1]["cohort_sales"]==[342000,360000]
    assert forecast(case(new=0,round=0))["exhausted"]==7
    assert forecast(case(churn=100))["months"][-1]["cohort_sales"][:-1]==[0]*23

def test_conflict(tmp_path):
    store=Registry(tmp_path/"runs.db")
    with ThreadPoolExecutor(6) as workers:
        results=list(workers.map(store.run,[case()]*12))
    assert all(row==results[0] for row in results)
    assert len(store.recent())==1
    with pytest.raises(ValueError):
        store.run(case(price=21))

def test_lock_and_damage(tmp_path):
    store=Registry(tmp_path/"runs.db")
    store.run(case())
    with closing(store.connect()) as db:
        db.execute("begin immediate")
        with pytest.raises(sqlite3.OperationalError):
            store.run(case(2))
        db.rollback()
        db.execute("update runs set payload='x'")
        db.commit()
    with pytest.raises(sqlite3.DatabaseError):
        store.get(case().key)
    assert store.get(case(2).key) is None

def test_api(tmp_path,monkeypatch):
    import server
    (tmp_path/".runtime").mkdir()
    monkeypatch.setattr(server,"ROOT",tmp_path)
    with TestClient(app) as client:
        body=case().model_dump()
        assert client.post("/runs",json=body).status_code==403
        assert client.post("/runs",json={**body,"new":-1},headers={"X-Lab":"local"}).status_code==422
        assert client.post("/runs",json=body,headers={"X-Lab":"local"}).status_code==200

@pytest.mark.skipif(os.getenv("RUNWAY_SUITE")=="fast",reason="populated scenario archive")
def test_populated(tmp_path):
    store=Registry(tmp_path/"scenario.db")
    for i in range(500):store.run(case(i,new=i))
    assert len(store.recent())==40
    assert store.get(case(0).key)["months"][0]["revenue"]==0

