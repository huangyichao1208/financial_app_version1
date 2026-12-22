import json
import sqlite3
from contextlib import closing


class CompanyProfileRepository:
    """Cache company profiles, shareholder data, annual reports and research by stock code in SQLite."""

    def __init__(self, database_path):
        """Use the same SQLite file as WatchlistRepository."""
        self.database_path = database_path

    def _connect(self):
        """Create the company cache on first use."""
        db = sqlite3.connect(self.database_path)
        db.row_factory = sqlite3.Row
        db.execute("""
            CREATE TABLE IF NOT EXISTS company_info (
                code TEXT PRIMARY KEY,
                main_business TEXT,
                product_names TEXT,
                business_scope TEXT,
                registered_address TEXT,
                office_address TEXT,
                fetched_at TEXT NOT NULL,
                partial INTEGER NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS shareholders (
                code TEXT NOT NULL,
                report_period TEXT NOT NULL,
                records TEXT NOT NULL,
                fetched_at TEXT NOT NULL,
                PRIMARY KEY (code, report_period)
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS annual_reports (
                code TEXT PRIMARY KEY,
                records TEXT NOT NULL,
                fetched_at TEXT NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS research_reports (
                code TEXT NOT NULL,
                title TEXT NOT NULL,
                institution TEXT NOT NULL,
                report_date TEXT NOT NULL,
                pdf_url TEXT NOT NULL,
                fetched_at TEXT NOT NULL,
                PRIMARY KEY (code, title, institution, report_date)
            )
        """)
        return db

    def get_info(self, code):
        """Read a saved profile or return None on a cache miss."""
        with closing(self._connect()) as db:
            row = db.execute("SELECT * FROM company_info WHERE code = ?", (code,)).fetchone()
            return dict(row) if row else None

    def save_info(self, info):
        """Update only fields that have a new value."""
        with closing(self._connect()) as db:
            db.execute("""
                INSERT INTO company_info (
                    code, main_business, product_names, business_scope,
                    registered_address, office_address, fetched_at, partial
                ) VALUES (
                    :code, :main_business, :product_names, :business_scope,
                    :registered_address, :office_address, :fetched_at, :partial
                )
                ON CONFLICT(code) DO UPDATE SET
                    main_business = COALESCE(excluded.main_business, main_business),
                    product_names = COALESCE(excluded.product_names, product_names),
                    business_scope = COALESCE(excluded.business_scope, business_scope),
                    registered_address = COALESCE(excluded.registered_address, registered_address),
                    office_address = COALESCE(excluded.office_address, office_address),
                    fetched_at = excluded.fetched_at,
                    partial = excluded.partial
            """, info)
            db.commit()

    def get_shareholders(self, code):
        """Load the latest saved shareholder report for this stock."""
        with closing(self._connect()) as db:
            row = db.execute("""
                SELECT report_period, records, fetched_at FROM shareholders
                WHERE code = ? ORDER BY report_period DESC LIMIT 1
            """, (code,)).fetchone()
        if row is None:
            return None

        report = dict(row)
        report["records"] = json.loads(report["records"])
        return report

    def save_shareholders(self, code, report_period, records, fetched_at):
        """Save the ordered list as one snapshot per stock and reporting period."""
        with closing(self._connect()) as db:
            db.execute("""
                INSERT INTO shareholders (code, report_period, records, fetched_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(code, report_period) DO UPDATE SET
                    records = excluded.records, fetched_at = excluded.fetched_at
            """, (code, report_period, json.dumps(records, ensure_ascii=False), fetched_at))
            db.commit()

    def get_annual_reports(self, code):
        """Read the cached list of annual report announcements for a stock."""
        with closing(self._connect()) as db:
            row = db.execute(
                "SELECT records, fetched_at FROM annual_reports WHERE code = ?", (code,)
            ).fetchone()
        if row is None:
            return None
        return {"records": json.loads(row["records"]), "fetched_at": row["fetched_at"]}

    def save_annual_reports(self, code, reports, fetched_at):
        """Replace the stock's previous list with one successful CNInfo response."""
        with closing(self._connect()) as db:
            db.execute("""
                INSERT INTO annual_reports (code, records, fetched_at) VALUES (?, ?, ?)
                ON CONFLICT(code) DO UPDATE SET
                    records = excluded.records, fetched_at = excluded.fetched_at
            """, (code, json.dumps(reports, ensure_ascii=False), fetched_at))
            db.commit()

    def get_research_reports(self, code):
        """Read saved reports newest first, including the most recent fetch time."""
        with closing(self._connect()) as db:
            rows = db.execute("""
                SELECT title, institution, report_date AS date, pdf_url AS url, fetched_at
                FROM research_reports WHERE code = ?
                ORDER BY report_date DESC, title, institution
            """, (code,)).fetchall()
        if not rows:
            return None
        return {
            "records": rows,
            "fetched_at": max(row["fetched_at"] for row in rows),
        }

    def save_research_reports(self, code, reports, fetched_at):
        """Merge filings and fill missing PDF links without losing saved links."""
        with closing(self._connect()) as db:
            for report in reports:
                db.execute("""
                    INSERT INTO research_reports
                        (code, title, institution, report_date, pdf_url, fetched_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(code, title, institution, report_date) DO UPDATE SET
                        pdf_url = CASE WHEN research_reports.pdf_url = ''
                                      THEN excluded.pdf_url ELSE research_reports.pdf_url END,
                        fetched_at = excluded.fetched_at
                """, (code, report["title"], report["institution"], report["date"],
                      report["url"], fetched_at))
            db.commit()
