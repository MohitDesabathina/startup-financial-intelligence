from contextlib import closing

import pytest
import sqlite3
from fastapi.testclient import TestClient

import registry
import server
from simulation import Config


def test_replay_avoids_forecast(tmp_path, monkeypatch):
    store = registry.Registry(tmp_path / "runs.sqlite")
    scenario = Config(key="1" * 32)
    saved = store.run(scenario)
    monkeypatch.setattr(registry, "forecast", lambda _: pytest.fail("replay reran forecast"))
    assert store.run(scenario) == saved
    with pytest.raises(registry.Conflict):
        store.run(Config(key=scenario.key, price=1800))


@pytest.mark.parametrize("column", ["id", "name"])
def test_snapshot_rejects_metadata_changes(tmp_path, column):
    store = registry.Registry(tmp_path / "runs.sqlite")
    store.run(Config(key="1" * 32))
    with closing(store.connect()) as db, db:
        db.execute(f"update runs set {column}=?", ("2" * 32,))
    with pytest.raises(sqlite3.DatabaseError):
        store.recent()


def test_legacy_snapshot_is_immutable(tmp_path, monkeypatch):
    import json
    import hashlib
    store = registry.Registry(tmp_path / "runs.sqlite")
    scenario = Config(key="a" * 32)
    inputs = scenario.model_dump(include=registry.LEGACY_FIELDS)
    result = registry.forecast(scenario)
    legacy = {"id": scenario.key, "inputs": inputs,
              **{k: result[k] for k in ("months", "cap", "exhausted")}}
    legacy["months"] = [{k: v for k,v in m.items() if k != "customers"} for m in legacy["months"]]
    raw = json.dumps(legacy, sort_keys=True)
    digest = hashlib.sha256(raw.encode()).hexdigest()
    with closing(store.connect()) as db, db:
        db.execute("insert into runs values (?,?,?,?)", (scenario.key, scenario.name, raw, digest))
    monkeypatch.setattr(registry, "forecast", lambda _: pytest.fail("recomputed old run"))
    assert store.get(scenario.key) == legacy
    assert store.run(scenario) == legacy
    with closing(store.connect()) as db:
        assert db.execute("select payload,digest from runs").fetchone() == (raw, digest)



