import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from lidar_agent.config import settings

def _get_conn() -> sqlite3.Connection:
    db_path = Path(settings.db_path)
    db_path.parent.mkdir(parents=True, exist_ok = True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db() -> None:
    with _get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS cleaning_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                mode TEXT NOT NULL,
                suction TEXT NOT NULL,
                cistern TEXT NOT NULL,
                clean_time_min INTEGER DEFAULT 0,
                clean_area_sqm INTEGER DEFAULT 0,
                battery_pct INTEGER DEFAULT 100,
                notes TEXT DEFAULT ''
            )
            """
        )

def log_cleaning_run(
        mode: str,
        suction: str,
        cistern: str,
        clean_time_min: int=0,
        clean_area_sqm: int=0,
        battery_pct: int=100,
        notes: str='',
    )->int:
    init_db()
    with _get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO cleaning_runs (
                created_at, mode, suction, cistern, clean_time_min, clean_area_sqm, battery_pct, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                datetime.now(timezone.utc).isoformat(),
                mode,
                suction,
                cistern,
                clean_time_min,
                clean_area_sqm,
                battery_pct,
                notes
            )
        )
        return cur.lastrowid

def get_cleaning_runs(limit:int=10)->list[dict]:
    init_db()
    with _get_conn() as conn:
        cur = conn.execute(
            """
            SELECT * FROM cleaning_runs
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,)
        )
        return [dict(row) for row in cur.fetchall()]

def get_cleaning_summary()-> dict:
    init_db()
    with _get_conn() as conn:
        cur = conn.execute(
            """
            SELECT
                COUNT(*) AS total_runs,
                SUM(clean_time_min) AS total_clean_time_min,
                SUM(clean_area_sqm) AS total_clean_area_sqm,
                AVG(battery_pct) AS avg_battery_pct
            FROM cleaning_runs
            """
        )
        row = cur.fetchone()
        return dict(row) if row else {}