from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable, List, Tuple

from .assistant import RCAResult

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "rca_history.db"


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS rca_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT DEFAULT (datetime('now')),
                system_type TEXT NOT NULL,
                root_cause TEXT NOT NULL,
                severity REAL NOT NULL,
                summary TEXT NOT NULL,
                actionable_step TEXT NOT NULL
            );
            """
        )
        conn.commit()


def save_analysis(result: RCAResult) -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO rca_history (
                system_type, root_cause, severity, summary, actionable_step
            ) VALUES (?, ?, ?, ?, ?);
            """,
            (
                result.system_type,
                result.root_cause,
                result.severity_score,
                result.summary,
                result.actionable_step,
            ),
        )
        conn.commit()


def fetch_recent(limit: int = 5) -> List[Tuple]:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            """
            SELECT created_at, system_type, root_cause, severity, summary, actionable_step
            FROM rca_history
            ORDER BY created_at DESC
            LIMIT ?;
            """,
            (limit,),
        )
        return cursor.fetchall()

