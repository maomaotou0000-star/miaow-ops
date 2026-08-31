from __future__ import annotations

import sqlite3
from pathlib import Path

from miaow_ops.models import OpsTask


class TaskRepository:
    def __init__(self, path: str | Path) -> None:
        self.path = str(path)
        self._create_schema()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def _create_schema(self) -> None:
        with self._connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    owner TEXT NOT NULL,
                    due_date TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    status TEXT NOT NULL
                )
            """)

    def list(self) -> list[OpsTask]:
        with self._connect() as connection:
            rows = connection.execute("SELECT * FROM tasks ORDER BY status, due_date, id").fetchall()
        return [OpsTask(**dict(row)) for row in rows]

    def add(self, task: OpsTask) -> int:
        with self._connect() as connection:
            cursor = connection.execute(
                "INSERT INTO tasks (title, owner, due_date, priority, status) VALUES (?, ?, ?, ?, ?)",
                (task.title, task.owner, task.due_date, task.priority, task.status),
            )
            return int(cursor.lastrowid)

    def set_status(self, task_id: int, status: str) -> None:
        with self._connect() as connection:
            connection.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, task_id))

    def seed_if_empty(self, tasks: list[OpsTask]) -> None:
        if not self.list():
            for task in tasks:
                self.add(task)
