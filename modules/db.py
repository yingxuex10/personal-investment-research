import sqlite3
from pathlib import Path

class Database:
    def __init__(self, path="data/research.db"):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with self._connect() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS watchlist (
                code TEXT PRIMARY KEY, name TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")

    def _connect(self):
        return sqlite3.connect(self.path)

    def add_watchlist(self, code, name=""):
        with self._connect() as con:
            con.execute("INSERT INTO watchlist(code,name) VALUES(?,?) ON CONFLICT(code) DO UPDATE SET name=excluded.name",
                        (code, name))

    def remove_watchlist(self, code):
        with self._connect() as con:
            con.execute("DELETE FROM watchlist WHERE code=?", (code,))

    def get_watchlist(self):
        with self._connect() as con:
            rows = con.execute("SELECT code,name,created_at FROM watchlist ORDER BY created_at DESC").fetchall()
        return [{"code":r[0],"name":r[1],"added_at":r[2]} for r in rows]
