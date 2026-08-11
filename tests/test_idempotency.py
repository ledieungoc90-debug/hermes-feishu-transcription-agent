import sqlite3
from pathlib import Path

from transcription_agent.idempotency import EventStore


def test_first_claim_succeeds_and_duplicate_fails(tmp_path: Path) -> None:
    store = EventStore(tmp_path / "bridge.sqlite3")

    assert store.claim("event-1") is True
    assert store.claim("event-1") is False


def test_claim_persists_across_store_instances(tmp_path: Path) -> None:
    database = tmp_path / "bridge.sqlite3"
    EventStore(database).claim("event-1")

    assert EventStore(database).claim("event-1") is False


def test_store_uses_delete_journal_mode(tmp_path: Path) -> None:
    database = tmp_path / "bridge.sqlite3"
    EventStore(database)

    with sqlite3.connect(database) as connection:
        mode = connection.execute("PRAGMA journal_mode").fetchone()[0]

    assert mode == "delete"
