"""SQLite-хранилище результатов тестирования (20 граф)."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from config import NUM_BLOCKS

DB_PATH = Path(__file__).resolve().parent / "results.db"

BLOCK_COLUMN_NAMES = [f"block{i}" for i in range(1, NUM_BLOCKS + 1)]

BLOCK_HEADERS = [
    f"Количество баллов по {i}-му блоку вопросов участника" for i in range(1, NUM_BLOCKS + 1)
]

TABLE_HEADERS = [
    "№ п/п",  # 1
    "Фамилия, имя, отчество участника",  # 2
    *BLOCK_HEADERS,  # 3–14
    "Общее количество баллов по всем блокам участника",  # 15
    "Симптомы выгорания (сводка)",  # 16
    "Симптомы выгорания по блокам",  # 17
    "Общий индекс",  # 18
    "Сообщение участнику",  # 19
    "Признаки профессионального выгорания",  # 20
]


def get_display_columns() -> list[tuple[str, str]]:
    """Ключи и короткие заголовки для таблицы администратора."""
    cols: list[tuple[str, str]] = [("id", "№"), ("full_name", "ФИО участника")]
    for i in range(1, NUM_BLOCKS + 1):
        cols.append((f"block{i}", f"Блок {i}"))
    cols.extend(
        [
            ("total", "Всего"),
            ("burnout_symptoms_summary", "Симптомы (сводка)"),
            ("burnout_symptoms_blocks", "Симптомы по блокам"),
            ("general_index", "Общий индекс"),
            ("export_signs", "Признаки выгорания"),
        ]
    )
    return cols


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _table_columns(conn: sqlite3.Connection) -> list[str]:
    rows = conn.execute("PRAGMA table_info(results)").fetchall()
    return [r[1] for r in rows]


def _create_results_table(conn: sqlite3.Connection) -> None:
    block_cols_sql = ",\n                ".join(f"{name} INTEGER NOT NULL" for name in BLOCK_COLUMN_NAMES)
    conn.execute(
        f"""
        CREATE TABLE results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            {block_cols_sql},
            total INTEGER NOT NULL,
            burnout_symptoms_summary TEXT NOT NULL,
            burnout_symptoms_blocks TEXT NOT NULL,
            general_index TEXT NOT NULL,
            participant_message TEXT NOT NULL,
            export_signs TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now', 'localtime'))
        )
        """
    )


def init_db() -> None:
    with get_connection() as conn:
        tables = {
            r[0]
            for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        if "results" not in tables:
            _create_results_table(conn)
            return

        existing = _table_columns(conn)
        if "block12" in existing:
            return

        # Миграция со старой схемы (4 блока)
        conn.execute("ALTER TABLE results RENAME TO results_old")
        _create_results_table(conn)
        old_cols = {r[1] for r in conn.execute("PRAGMA table_info(results_old)").fetchall()}
        block_select = ", ".join(
            f"COALESCE(block{i}, 0)" if f"block{i}" in old_cols else "0" for i in range(1, NUM_BLOCKS + 1)
        )
        conn.execute(
            f"""
            INSERT INTO results (
                full_name, {", ".join(BLOCK_COLUMN_NAMES)}, total,
                burnout_symptoms_summary, burnout_symptoms_blocks,
                general_index, participant_message, export_signs
            )
            SELECT
                full_name,
                {block_select},
                COALESCE(total, 0),
                COALESCE(burnout_symptoms_summary, ''),
                COALESCE(burnout_symptoms_blocks, '—'),
                COALESCE(general_index, ''),
                COALESCE(participant_message, ''),
                COALESCE(export_signs, '')
            FROM results_old
            """
        )
        conn.execute("DROP TABLE results_old")


def insert_result(full_name: str, data: dict) -> int:
    block_values = [data[f"block{i}"] for i in range(1, NUM_BLOCKS + 1)]
    placeholders = ", ".join("?" * (len(block_values) + 7))

    with get_connection() as conn:
        cur = conn.execute(
            f"""
            INSERT INTO results (
                full_name, {", ".join(BLOCK_COLUMN_NAMES)}, total,
                burnout_symptoms_summary, burnout_symptoms_blocks,
                general_index, participant_message, export_signs
            ) VALUES ({placeholders})
            """,
            (
                full_name.strip(),
                *block_values,
                data["total"],
                data["burnout_symptoms_summary"],
                data["burnout_symptoms_blocks"],
                data["general_index"],
                data["participant_message"],
                data["export_signs"],
            ),
        )
        return int(cur.lastrowid)


def fetch_all() -> list[sqlite3.Row]:
    with get_connection() as conn:
        return list(conn.execute("SELECT * FROM results ORDER BY id ASC").fetchall())
