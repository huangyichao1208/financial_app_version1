import sqlite3
from contextlib import closing
from pathlib import Path


class MarketRepository:
    """Store daily sentiment indicators in the same SQLite file as the web app."""

    DEFAULT_DB = Path(__file__).resolve().parent / "watchlists.sqlite3"

    def __init__(self, database_path):
        """Accept a separate path for tests and manual imports."""
        self.database_path = database_path

    def _connect(self):
        """Initialize the two independent daily histories."""
        db = sqlite3.connect(self.database_path, timeout=30)
        db.row_factory = sqlite3.Row
        db.execute("""
            CREATE TABLE IF NOT EXISTS market_amount (
                date TEXT PRIMARY KEY,
                sh_amount REAL NOT NULL,
                sz_amount REAL NOT NULL,
                total_amount REAL NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS market_break_rate (
                date TEXT PRIMARY KEY,
                zt_count INTEGER NOT NULL,
                zb_count INTEGER NOT NULL,
                break_rate REAL NOT NULL
            )
        """)
        return db

    def list_amounts(self):
        """Return daily turnover in yuan, newest first."""
        with closing(self._connect()) as db:
            return db.execute("SELECT * FROM market_amount ORDER BY date DESC").fetchall()

    def list_break_rates(self):
        """Return daily limit-up and failed limit-up counts, newest first."""
        with closing(self._connect()) as db:
            return db.execute("SELECT * FROM market_break_rate ORDER BY date DESC").fetchall()

    def save_amount(self, day, sh, sz):
        """Insert or correct a complete pair of exchange totals."""
        with closing(self._connect()) as db:
            db.execute("""
                INSERT INTO market_amount VALUES (?, ?, ?, ?)
                ON CONFLICT(date) DO UPDATE SET
                    sh_amount = excluded.sh_amount, sz_amount = excluded.sz_amount,
                    total_amount = excluded.total_amount
            """, (day.isoformat(), sh, sz, sh + sz))
            db.commit()

    def save_break_rate(self, day, limit_up, broken, rate):
        """Save one validated pool result per trading date."""
        with closing(self._connect()) as db:
            db.execute("""
                INSERT INTO market_break_rate VALUES (?, ?, ?, ?)
                ON CONFLICT(date) DO UPDATE SET
                    zt_count = excluded.zt_count, zb_count = excluded.zb_count,
                    break_rate = excluded.break_rate
            """, (day.isoformat(), limit_up, broken, rate))
            db.commit()
