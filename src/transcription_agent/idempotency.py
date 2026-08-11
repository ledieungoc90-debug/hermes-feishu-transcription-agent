import sqlite3
from datetime import datetime, timezone
from pathlib import Path


class EventStore:
    def __init__(self, database_path: Path) -> None:
        self._database_path = database_path
        database_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute("PRAGMA journal_mode=DELETE")
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS claimed_events (
                    event_id TEXT PRIMARY KEY,
                    claimed_at TEXT NOT NULL
                )
                """
            )

    def claim(self, event_id: str) -> bool:
        claimed_at = datetime.now(timezone.utc).isoformat()
        with self._connect() as connection:
            cursor = connection.execute(
                "INSERT OR IGNORE INTO claimed_events(event_id, claimed_at) VALUES (?, ?)",
                (event_id, claimed_at),
            )
            return cursor.rowcount == 1

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self._database_path, timeout=5)
        connection.execute("PRAGMA busy_timeout=5000")
        return connection
