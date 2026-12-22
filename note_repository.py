import sqlite3
from contextlib import closing
from datetime import datetime


class NoteRepository:
    """Store plain-text notes by stock code across all watchlists."""

    def __init__(self, database_path):
        """Use the same SQLite file as the watchlists."""
        self.database_path = database_path

    def _connect(self):
        """Open the database and create the notes table on first use."""
        db = sqlite3.connect(self.database_path)
        db.row_factory = sqlite3.Row
        db.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT NOT NULL,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        return db

    def list_notes(self, code):
        """List the company's newest notes first, breaking ties by ID."""
        with closing(self._connect()) as db:
            return db.execute("""
                SELECT * FROM notes WHERE code = ?
                ORDER BY created_at DESC, id DESC
            """, (code,)).fetchall()

    def get_note(self, code, note_id):
        """Find one note belonging to the selected company."""
        with closing(self._connect()) as db:
            return db.execute(
                "SELECT * FROM notes WHERE code = ? AND id = ?", (code, note_id)
            ).fetchone()

    def add_note(self, code, title, content):
        """Save a new note and return its ID."""
        created_at = datetime.now().isoformat(timespec="seconds")
        with closing(self._connect()) as db:
            cursor = db.execute("""
                INSERT INTO notes (code, title, content, created_at) VALUES (?, ?, ?, ?)
            """, (code, title, content, created_at))
            db.commit()
            return cursor.lastrowid

    def update_note(self, code, note_id, title, content):
        """Change the title and body without changing the creation time."""
        with closing(self._connect()) as db:
            cursor = db.execute("""
                UPDATE notes SET title = ?, content = ? WHERE code = ? AND id = ?
            """, (title, content, code, note_id))
            db.commit()
            return cursor.rowcount == 1

    def delete_note(self, code, note_id):
        """Delete only the selected company's matching note."""
        with closing(self._connect()) as db:
            cursor = db.execute(
                "DELETE FROM notes WHERE code = ? AND id = ?", (code, note_id)
            )
            db.commit()
            return cursor.rowcount == 1
