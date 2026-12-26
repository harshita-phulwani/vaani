"""Tickets in SQLite, plus the demo eligibility rule."""
from __future__ import annotations

import sqlite3
import threading


class Store:
    def __init__(self, path: str = ":memory:") -> None:
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.lock = threading.Lock()
        with self.lock, self.db:
            self.db.execute("CREATE TABLE IF NOT EXISTS tickets (id INTEGER PRIMARY KEY AUTOINCREMENT, category TEXT, area INTEGER, state TEXT DEFAULT 'open')")
            if not self.db.execute("SELECT 1 FROM sqlite_sequence WHERE name = 'tickets'").fetchone():
                self.db.execute("INSERT INTO sqlite_sequence VALUES ('tickets', 4000)")  # four digits are easy to say

    def add(self, category: str, area: int) -> int:
        with self.lock, self.db:
            return self.db.execute("INSERT INTO tickets (category, area) VALUES (?, ?)", (category, area)).lastrowid

    def get(self, ticket: int) -> tuple[str, int, str] | None:
        with self.lock:
            return self.db.execute("SELECT category, area, state FROM tickets WHERE id = ?", (ticket,)).fetchone()

    def close(self) -> None:
        self.db.close()


def eligible(age: int, income: int) -> bool:
    """An invented rule for the demo. It is not a real government scheme."""
    return age >= 60 and income <= 200_000
