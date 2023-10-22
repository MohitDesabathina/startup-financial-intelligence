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







