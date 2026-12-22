import json
import os
import sqlite3
import threading
from datetime import datetime, timedelta, timezone

import config as C

TZ = timezone(timedelta(hours=6))
_lock = threading.Lock()
_conn = None


def _db():
    global _conn
    if _conn is None:
        os.makedirs(os.path.dirname(C.DB_PATH), exist_ok=True)
        _conn = sqlite3.connect(C.DB_PATH, check_same_thread=False)
        _conn.row_factory = sqlite3.Row
    return _conn


def init():
    with _lock:
        db = _db()
        db.execute(
            """CREATE TABLE IF NOT EXISTS accounts (
                   uid TEXT PRIMARY KEY,
                   password TEXT NOT NULL,
                   failed_until TEXT,
                   last_err TEXT)"""
        )
        db.execute(
            """CREATE TABLE IF NOT EXISTS glory (
                   uid TEXT, day TEXT, points INTEGER DEFAULT 0,
                   PRIMARY KEY (uid, day))"""
        )
        db.execute(
            """CREATE TABLE IF NOT EXISTS events (
                   ts TEXT, uid TEXT, event TEXT, detail TEXT)"""
        )
        db.commit()
    seed_from_env()


def seed_from_env():
    raw = os.environ.get("ACCOUNTS", "").strip()
    if not raw:
        return
    for acc in json.loads(raw):
        add_account(acc["uid"], acc["password"])


def add_account(uid: str, password: str):
    with _lock:
        _db().execute(
            "INSERT OR IGNORE INTO accounts (uid, password) VALUES (?,?)",
            (uid, password),
        )
        _db().commit()


def accounts():
    with _lock:
        return [dict(r) for r in _db().execute("SELECT * FROM accounts")]


def password(uid: str) -> str:
    with _lock:
        row = _db().execute("SELECT password FROM accounts WHERE uid=?", (uid,)).fetchone()
        return row["password"] if row else ""


def mark_failed(uid: str, minutes: int, err: str):
    until = (datetime.now(TZ) + timedelta(minutes=minutes)).isoformat(timespec="seconds")
    with _lock:
        _db().execute("UPDATE accounts SET failed_until=?, last_err=? WHERE uid=?",
                      (until, err[:200], uid))
        _db().commit()


def is_failed(uid: str) -> bool:
    with _lock:
        row = _db().execute("SELECT failed_until FROM accounts WHERE uid=?", (uid,)).fetchone()
    if not row or not row["failed_until"]:
        return False
    return row["failed_until"] > datetime.now(TZ).isoformat(timespec="seconds")


def day_key() -> str:
    now = datetime.now(TZ)
    if now.hour < C.RESET_HOUR:
        now -= timedelta(days=1)
    return now.strftime("%Y-%m-%d")


def glory(uid: str) -> int:
    with _lock:
        row = _db().execute("SELECT points FROM glory WHERE uid=? AND day=?",
                            (uid, day_key())).fetchone()
    return row["points"] if row else 0


def add_glory(uid: str, n: int):
    with _lock:
        _db().execute(
            """INSERT INTO glory (uid, day, points) VALUES (?,?,?)
               ON CONFLICT(uid, day) DO UPDATE SET points = points + ?""",
            (uid, day_key(), n, n),
        )
        _db().commit()


def event(uid: str, name: str, detail: str = ""):
    with _lock:
        _db().execute("INSERT INTO events (ts, uid, event, detail) VALUES (?,?,?,?)",
                      (datetime.now(TZ).isoformat(timespec="seconds"), uid, name, detail[:300]))
        _db().commit()


def snapshot():
    day = day_key()
    with _lock:
        rows = _db().execute(
            """SELECT a.uid, a.failed_until, a.last_err,
                      COALESCE(g.points, 0) AS points
               FROM accounts a
               LEFT JOIN glory g ON g.uid = a.uid AND g.day = ?""",
            (day,),
        ).fetchall()
        ev = _db().execute(
            "SELECT * FROM events ORDER BY ts DESC LIMIT 20").fetchall()
    return {
        "day": day,
        "accounts": [dict(r) for r in rows],
        "recent": [dict(r) for r in ev],
        "total_today": sum(r["points"] for r in rows),
    }
