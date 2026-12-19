# FR-01 — Single-quarter list

Flask handles GET /gap-stocks in app.py. Each request reads the configured local file, derives the reporting quarter from its filename and sorts the records in memory. Jinja renders a read-only HTML table. This keeps Roger's file as the sole data source and avoids a database or import step for one small list.

## FR-02 — Period selection

A GET form sends year and quarter as query parameters so the view can be bookmarked. Flask checks the year against discovered years and the quarter against the four quarter-end codes before constructing the filename. STOCK_FILE still sets the default period and data directory.

## FR-03 — Sort direction

The GET form submits sort with year and quarter. Flask validates asc or desc. Python sorts by newest announcement first, then by numeric gap gain. The second sort preserves the first sort's order for tied gains.

## FR-04 — Company details

GET /company/<code> keeps the code as text to preserve leading zeros. Both routes use selected_period() for filters and load_stocks() for JSON. Only the gap stocks page sorts. Jinja's url_for builds links in both directions with the same filters.

## FR-05 — Watchlists

Flask routes handle GET for display and POST followed by a redirect for changes. The watchlists module searches local quarterly files newest first. Manual entries need a six-digit code and name. There is no external lookup.

SQLite creates watchlists.sqlite3 locally on first use. The categorized_stocks table uses (category, code) as its primary key and stores codes as text to preserve leading zeros. Parameterized queries keep data separate from SQL. Each operation closes its connection. Tests substitute a temporary database.

Routes in app.py create a WatchlistRepository using the current DATABASE setting. The repository stores the path and owns SQLite connections, table creation and queries. It can run independently of Flask. Category definitions and JSON lookup remain in watchlists.py.

## FR-06 — Navigation

| URL | Flask view | Template | Purpose |
| --- | --- | --- | --- |
| `/` | `index()` | `index.html` | My Watchlists, defaulting to Information Gap |
| `/watchlists/<category>` | `index(category)` | `index.html` | Selected watchlist |
| `/gap-stocks` | `gap_stocks()` | `gap_stocks.html` | Quarterly filters, sorting and stock list |
| `/company/<code>` | `company(code)` | `company.html` | Company details for the selected quarter |

Watchlist changes redirect to the selected category. Company details link back to the filtered gap stocks list.
