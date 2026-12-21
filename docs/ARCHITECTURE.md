# FR-01 — Single-quarter list

Flask handles GET /gap-stocks in app.py. Each request reads the configured local file, derives the reporting quarter from its filename and sorts the records in memory. Jinja renders a read-only HTML table. This keeps Roger's file as the sole data source and avoids a database or import step for one small list.

## FR-02 — Period selection

A GET form sends year and quarter as query parameters so the view can be bookmarked. Flask checks the year against discovered years and the quarter against the four quarter-end codes before constructing the filename. STOCK_FILE still sets the default period and data directory.

## FR-03 — Sort direction

The GET form submits sort with year and quarter. Flask validates asc or desc. Python sorts by newest announcement first, then by numeric gap gain. The second sort preserves the first sort's order for tied gains.

## FR-04 — Company details

GET /company/<code> keeps the code as text to preserve leading zeros. Both routes use selected_period() for filters and load_stocks() for JSON. Only the gap stocks page sorts. Jinja's url_for builds links in both directions with the same filters.

## FR-05 — Watchlists

Flask routes handle GET for display and POST followed by a redirect for changes. StockMatch searches local quarterly files newest first.

SQLite creates watchlists.sqlite3 locally on first use. The categorized_stocks table uses (category, code) as its primary key and stores codes as text to preserve leading zeros. Parameterized queries keep data separate from SQL. Each operation closes its connection. Tests substitute a temporary database.

Routes in app.py create a WatchlistRepository using the current DATABASE setting. The repository stores the path and owns SQLite connections, table creation and queries. It can run independently of Flask.

## FR-06 — Navigation

| URL | Flask view | Template | Purpose |
| --- | --- | --- | --- |
| `/` | `index()` | `index.html` | My Watchlists, defaulting to Information Gap |
| `/watchlists/<category>` | `index(category)` | `index.html` | Selected watchlist |
| `/gap-stocks` | `gap_stocks()` | `gap_stocks.html` | Quarterly filters, sorting and stock list |
| `/company/<code>` | `company(code)` | `company.html` | Company details for the selected quarter |

Watchlist changes redirect to the selected category. Company details link back to the filtered gap stocks list.

## FR-07 — Watchlist lookup and company previews

A failed lookup redirects to the current category with the missing query. The template displays a single inline message. There is no manual entry or external request.

GET /watchlists/<category>/<code>/info uses WatchlistRepository.get_stock() to read a saved company. The section query parameter selects the placeholder in watchlist_info.html.

CompanyService in company_service.py provides one method per section. The route validates the section and passes it with the stock code to get_section(). Only the selected method runs. Each method currently returns placeholder text rendered by Jinja as `{{ message }}`.

### Stylesheets

Each template loads `static/css/base.css` first, then the stylesheet matching its filename. Shared typography, layout, forms, tables, navigation and responsive rules live in base.css.

| Stylesheet | Responsibility |
| --- | --- |
| index.css | Watchlist header and removal controls |
| gap_stocks.css | Gap gain column emphasis |
| company.css | Quarterly company details |
| watchlist_info.css | Company section previews |

## FR-08 — StockMatch and AKShareClient

The add route imports AKShareClient and injects an instance and the configured JSON folder into StockMatch. The matcher returns a (code, name) pair on success. On a local miss it calls the client once. Its find_stock method currently uses pass, so it returns None without network access. The route handles the result and WatchlistRepository saves matches. CompanyService continues to handle detail sections only.

### Shared constants

FR-08 moved `QUARTERS`, `CATEGORIES` and `COMPANY_SECTIONS` into `constants.py`. The Flask routes import all three dictionaries, and the watchlist tests import `COMPANY_SECTIONS` directly. Database and stock file paths remain in `app.config`.
