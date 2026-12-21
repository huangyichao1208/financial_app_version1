# Financial App Version 1

Run `uv run app.py` from this folder and open http://127.0.0.1:5000/.

The homepage opens My Watchlists. Click **Net Profit Gap Stocks** at the top right.
Choose Year, Quarter and Gap gain order and click Apply. For example, 2025 Q3 with lowest gains first opens
`/gap-stocks?year=2025&quarter=0930&sort=asc`. To add data, put your UTF-8 JSON file in
`data/gapstocks/` and refresh. Edit `STOCK_FILE` in `app.py` and restart
only to change the default. Use `gapstock_YYYYMMDD.json`
with a quarter end of 0331, 0630, 0930 or 1231. Follow the supplied file's
array format, with text stock codes, ISO dates and numeric fractional gains.

Run `uv run pytest` for tests.

Click a company name for quarterly details. The back link keeps your filters.

Open **My Watchlists** to manage four categories. Add a company from its
detail page or search by code or exact name in your quarterly files. If no match
is found, an inline message explains that AKShare lookup is planned. Remove deletes
only the selected membership.

Your personal lists live in `watchlists.sqlite3` in the project root. Git
ignores this local file. Back it up separately with the app stopped.

Click **link** in the **Information** column to preview six company sections.

Edit shared styles in `static/css/base.css`. Each template also loads its
own stylesheet, for example `templates/index.html` loads `static/css/index.css`.
