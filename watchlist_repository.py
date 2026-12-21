import sqlite3
from contextlib import closing


class WatchlistRepository:
    """
    Store watchlist memberships in a local SQLite database.
    Display CRUD philosophy.
    """

    def __init__(self, database_path):
        """Store the database path for future watchlist operations."""
        self.database_path = database_path

    def _connect(self):
        """Open the local watchlist database and create its table on first use."""
        db = sqlite3.connect(self.database_path)
        db.row_factory = sqlite3.Row
        db.execute("""
            CREATE TABLE IF NOT EXISTS categorized_stocks (
                category TEXT NOT NULL,
                code TEXT NOT NULL,
                name TEXT NOT NULL,
                PRIMARY KEY (category, code)
            )
        """)
        return db

    def list_stocks(self, category):
        """Return stock codes and names in the selected watchlist, sorted by code."""
        with closing(self._connect()) as db:
            return db.execute(
                "SELECT code, name FROM categorized_stocks WHERE category = ? ORDER BY code",
                (category,),
            ).fetchall()

    def get_stock(self, category, code):
        """Find one saved company in the selected watchlist."""
        with closing(self._connect()) as db:
            return db.execute(
                "SELECT code, name FROM categorized_stocks WHERE category = ? AND code = ?",
                (category, code),
            ).fetchone()

    def save_stock(self, category, code, name):
        """Add a stock to the selected watchlist or update its name if already listed."""
        with closing(self._connect()) as db:
            db.execute("""
                INSERT INTO categorized_stocks (category, code, name) VALUES (?, ?, ?)
                ON CONFLICT(category, code) DO UPDATE SET name = excluded.name
            """, (category, code, name))
            db.commit()

    def remove_stock(self, category, code):
        """Remove the stock from the selected watchlist only."""
        with closing(self._connect()) as db:
            db.execute(
                "DELETE FROM categorized_stocks WHERE category = ? AND code = ?",
                (category, code),
            )
            db.commit()
