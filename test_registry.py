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


def test_private_errors_and_conflicting_requests(tmp_path, monkeypatch):
    (tmp_path / ".runtime").mkdir()
    monkeypatch.setattr(server, "ROOT", tmp_path)
    with TestClient(server.app) as client:
        headers = {"X-Lab":"local"}
        body = {"key":"a" * 32, "name":"Internal"}
        response = client.post("/runs", json=body, headers=headers)
        assert response.status_code == 200
        assert response.headers["cache-control"] == "no-store"
        assert response.headers["x-frame-options"] == "DENY"
        assert client.post("/runs", json={**body, "price":222}, headers=headers).status_code == 409
        error = client.post("/runs", json={**body, "key":"private-name"}, headers=headers)
        assert error.status_code == 422
        assert "private-name" not in error.text
        assert client.get("/runs/nope").status_code == 404
        with closing(server.app.state.registry.connect()) as db, db:
            db.execute("update runs set name='different'")
        error = client.get("/runs")
        assert error.status_code == 503
        assert "Internal" not in error.text

