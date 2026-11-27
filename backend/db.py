"""Tiny SQLite storage layer. One table, no ORM, zero setup."""
import json
import os
import sqlite3
import threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.getenv("DB_PATH") or os.path.join(ROOT, "data", "raksha.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

_lock = threading.RLock()
_conn = sqlite3.connect(DB_PATH, check_same_thread=False)
_conn.row_factory = sqlite3.Row

JSON_FIELDS = ("resources", "reasons", "missing")
COLUMNS = {
    "created_at": "REAL",
    "source": "TEXT",
    "lang": "TEXT",
    "reporter": "TEXT",
    "raw_text": "TEXT",
    "english_text": "TEXT",
    "summary": "TEXT",
    "incident": "TEXT",
    "location_name": "TEXT",
    "lat": "REAL",
    "lng": "REAL",
    "loc_conf": "REAL",
    "base_score": "INTEGER",
    "score": "INTEGER",
    "level": "TEXT",
    "people": "INTEGER",
    "resources": "TEXT",
    "reasons": "TEXT",
    "missing": "TEXT",
    "confidence": "REAL",
    "status": "TEXT",
    "cluster_id": "INTEGER",
    "cluster_size": "INTEGER",
    "duplicate_of": "INTEGER",
    "reply_text": "TEXT",
    "reply_lang": "TEXT",
}

with _lock:
    cols = ", ".join(f"{k} {v}" for k, v in COLUMNS.items())
    _conn.execute(f"CREATE TABLE IF NOT EXISTS reports (id INTEGER PRIMARY KEY AUTOINCREMENT, {cols})")
    _conn.commit()


def _enc(d: dict) -> dict:
    out = {}
    for k, v in d.items():
        if k not in COLUMNS:
            continue
        out[k] = json.dumps(v, ensure_ascii=False) if k in JSON_FIELDS else v
    return out


def _row(r) -> dict:
    d = dict(r)
    for k in JSON_FIELDS:
        try:
            d[k] = json.loads(d[k]) if d.get(k) else []
        except Exception:
            d[k] = []
    return d


def insert(d: dict) -> int:
    d = _enc(d)
    with _lock:
        cur = _conn.execute(
            f"INSERT INTO reports ({', '.join(d)}) VALUES ({', '.join('?' for _ in d)})", list(d.values())
        )
        _conn.commit()
        return cur.lastrowid


def update(rid: int, d: dict) -> None:
    d = _enc(d)
    if not d:
        return
    with _lock:
        _conn.execute(f"UPDATE reports SET {', '.join(k + '=?' for k in d)} WHERE id=?", list(d.values()) + [rid])
        _conn.commit()


def get(rid: int):
    with _lock:
        r = _conn.execute("SELECT * FROM reports WHERE id=?", (rid,)).fetchone()
    return _row(r) if r else None


def all() -> list:
    with _lock:
        rows = _conn.execute("SELECT * FROM reports ORDER BY id").fetchall()
    return [_row(r) for r in rows]


def clear() -> None:
    with _lock:
        _conn.execute("DELETE FROM reports")
        _conn.execute("DELETE FROM sqlite_sequence WHERE name='reports'")
        _conn.commit()
