"""Durable, ordered history for the single-process local analyst API."""

import sqlite3
from collections.abc import Iterator
from contextlib import closing

from veripay_analyst_api.models import ScoreResponse, TransactionInput


class DecisionJournal:
    def __init__(self, path: str) -> None:
        self.path = path
        with closing(sqlite3.connect(path)) as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS decisions ("
                "id TEXT PRIMARY KEY, payment TEXT NOT NULL, score TEXT NOT NULL)"
            )

    def record(self, tx: TransactionInput, score: ScoreResponse) -> None:
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute(
                "INSERT INTO decisions VALUES (?, ?, ?)",
                (tx.transaction_id, tx.model_dump_json(), score.model_dump_json()),
            )

    def history(self) -> Iterator[tuple[TransactionInput, ScoreResponse]]:
        with closing(sqlite3.connect(self.path)) as db:
            for payment, score in db.execute("SELECT payment, score FROM decisions ORDER BY rowid"):
                yield (
                    TransactionInput.model_validate_json(payment),
                    ScoreResponse.model_validate_json(score),
                )
