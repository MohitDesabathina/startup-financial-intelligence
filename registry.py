"""Immutable financial scenarios. SHA-256 detects accidental damage, not hostile edits."""
import hashlib
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any

from simulation import Config, forecast

Record = dict[str, Any]
LEGACY_FIELDS = {"key", "name", "new", "churn", "price", "payroll", "round", "valuation", "spike"}


class Conflict(ValueError):
    """The ID belongs to another request."""


class Registry:
    def connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path, timeout=1)

    def __init__(self, path: Path) -> None:
        self.path = path
        with closing(self.connect()) as db:
            db.execute("pragma journal_mode=wal")
            db.execute("create table if not exists runs(id text primary key, name text, payload text, digest text)")

    @staticmethod
    def decode(row: tuple[str, str, str, str]) -> Record:
        key, name, raw, digest = row
        if not isinstance(raw, str) or hashlib.sha256(raw.encode()).hexdigest() != digest:
            raise sqlite3.DatabaseError("Record changed")
        try:
            record = json.loads(raw)
            inputs = Config.model_validate(record["inputs"])
            if (record["id"] != key or inputs.key != key or inputs.name != name
                    or inputs.model_dump() != record["inputs"]):
                raise ValueError("Metadata mismatch")
        except (KeyError, TypeError, ValueError, RecursionError) as error:
            raise sqlite3.DatabaseError("Invalid stored record") from error
        return record

    def _lookup(self, db: sqlite3.Connection, key: str) -> Record | None:
        row = db.execute("select id,name,payload,digest from runs where id=?", (key,)).fetchone()
        return self.decode(row) if row else None

    def get(self, key: str) -> Record | None:
        with closing(self.connect()) as db:
            return self._lookup(db, key)

    def snapshot(self) -> list[Record]:
        # One SQLite read statement establishes the same snapshot for all rows.
        with closing(self.connect()) as db:
            rows = db.execute("select id,name,payload,digest from runs order by rowid desc limit 40").fetchall()
        return [self.decode(row) for row in rows]

    @staticmethod
    def summaries(records: list[Record]) -> list[dict[str, str]]:
        return [{"id": row["id"], "name": row["inputs"]["name"]} for row in records]

    def recent(self) -> list[dict[str, str]]:
        return self.summaries(self.snapshot())

    @staticmethod
    def _check(record: Record, inputs: Record) -> Record:
        if record["inputs"] != inputs:
            raise Conflict("Conflicting request")
        return record

    def run(self, config: Config) -> Record:
        inputs = config.model_dump()
        with closing(self.connect()) as db:
            prior = self._lookup(db, config.key)
            if prior is not None:
                return self._check(prior, inputs)
            # Do not hold a write lock during forecasting. Concurrent first attempts
            # may compute twice, but only one is committed and returned.
            record = {"id": config.key, "inputs": inputs, **forecast(config)}
            raw = json.dumps(record, sort_keys=True, allow_nan=False)
            digest = hashlib.sha256(raw.encode()).hexdigest()
            with db:
                db.execute("insert into runs values(?,?,?,?) on conflict(id) do nothing",
                           (config.key, config.name, raw, digest))
                saved = self._lookup(db, config.key)
                if saved is None:
                    raise sqlite3.DatabaseError("Missing inserted record")
                return self._check(saved, inputs)

