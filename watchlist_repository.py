import sqlite3
from contextlib import closing
from uuid import uuid4


class WatchlistRepository:
    """
    Store watchlist categories and stock memberships in SQLite.
    """

    def __init__(self, database_path):
        """Store the database path for future watchlist operations."""
        self.database_path = database_path

    def _connect(self):
        """Open the local watchlist database and create its tables on first use."""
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
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name = 'watchlists'").fetchone():
            self._initialize_categories(db)
        return db

    def _initialize_categories(self, db):
        """Create the watchlists table and insert the four default categories once."""
        with db:
            db.execute("BEGIN IMMEDIATE")
            # Another request may have initialized the table while we waited.
            if db.execute("SELECT 1 FROM sqlite_master WHERE name = 'watchlists'").fetchone():
                return
            db.execute("""
                CREATE TABLE watchlists (
                    category TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    name_key TEXT NOT NULL UNIQUE
                )
            """)
            defaults = {
                "info_gap": "Information Gap",
                "resources": "Resource Companies",
                "national_champions": "National Champions",
                "recent_ipos": "Recent IPOs",
            }
            for category, name in defaults.items():
                db.execute("INSERT INTO watchlists VALUES (?, ?, ?)",
                           (category, name, name.casefold()))

    def list_categories(self):
        """Return all remaining watchlists in creation order."""
        with closing(self._connect()) as db:
            return dict(db.execute("SELECT category, name FROM watchlists ORDER BY rowid"))

    def add_category(self, name):
        """Give each new watchlist a unique URL even when reusing a deleted name."""
        name = name.strip()
        if not name:
            raise ValueError("Enter a watchlist name.")

        category = f"custom_{uuid4().hex}"
        with closing(self._connect()) as db:
            cursor = db.execute("""
                INSERT INTO watchlists (category, name, name_key) VALUES (?, ?, ?)
                ON CONFLICT(name_key) DO NOTHING
            """, (category, name, name.casefold()))
            if not cursor.rowcount:
                raise ValueError("A watchlist with this name already exists.")
            db.commit()
        return category

    def delete_category(self, category):
        """Delete one list and its memberships together, keeping shared profiles."""
        with closing(self._connect()) as db:
            cursor = db.execute("DELETE FROM watchlists WHERE category = ?", (category,))
            if not cursor.rowcount:
                return False
            db.execute("DELETE FROM categorized_stocks WHERE category = ?", (category,))
            db.commit()
            return True

    def list_stocks(self, category):
        """
        Return stock codes and names in the selected watchlist, sorted by code.
        The return value is rows of data.
        The data type for the data in each row in the database is sqlite3.Row, which is a class by sqlite3.
        """

        with closing(self._connect()) as db:
            return db.execute(
                "SELECT code, name FROM categorized_stocks WHERE category = ? ORDER BY code",
                (category,),
            ).fetchall()

    def get_stock(self, category, code):
        """
        Find one saved company in the selected watchlist.
        The data type for return value is instance of sqlite3.Row, including code and name attribute.
        """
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
