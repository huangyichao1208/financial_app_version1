# Financial App Version 1

Run `uv run financial_app_server.py` from this folder and open http://127.0.0.1:5000/.

The homepage opens My Watchlists. Click **Net Profit Gap Stocks** at the top right.
Choose Year, Quarter and Gap gain order and click Apply. For example, 2025 Q3 with lowest gains first opens
`/gap-stocks?year=2025&quarter=0930&sort=asc`. To add data, put your UTF-8 JSON file in
`data/gapstocks/` and refresh. Edit `STOCK_FILE` in `financial_app_server.py` and restart
only to change the default. Use `gapstock_YYYYMMDD.json`
with a quarter end of 0331, 0630, 0930 or 1231. Follow the supplied file's
array format, with text stock codes, ISO dates and numeric fractional gains.

Run `uv run pytest` for tests.

In **My Watchlists**, click **+ New watchlist**, enter a unique name and click
**Create**. To delete any list, including one of the four original lists,
select it and click **Delete watchlist**. Review its name and stock count,
then choose **Confirm deletion** or **Cancel**. Deletion permanently removes
the list and its memberships. Other lists and cached company profiles remain.
If no lists remain, the homepage opens the creation form.

In **Net Profit Gap Stocks**, click a company name, choose a watchlist and
click **Add** to open that list. **Cancel** keeps your filters and makes no changes.
You can also search by code or exact name on the watchlist page. For unmatched
six-digit codes, AKShare checks CNInfo and then THS. Names are searched locally only. Remove deletes
only the selected membership.

Your personal lists live in `watchlists.sqlite3` in the project root. Git
ignores this local file. Back it up separately with the app stopped.

Click **link** in the **Information** column to open Company Info.
The first successful visit saves company data in watchlists.sqlite3. Later
visits use that local copy across all categories. Click **Refresh** at the
top right of Company Info to fetch updates. Last updated is the local time
of the most recent successful or partial update. Older fields are kept when
a provider has no new value.

Open **Shareholders** to see the latest available top ten shareholders.
The first lookup checks completed quarters from newest to oldest. Subsequent
visits use SQLite. Click **Refresh** to check for a newer report or update
the current one. An unsuccessful refresh leaves the last saved report intact.

Open **Annual Reports** for CNInfo announcements from January 1 five years ago
through today. Click a linked title to open the filing or summary in a new tab.
The app caches the list in SQLite. **Refresh** checks for new announcements and
keeps the last saved list if the request fails or returns no results.
Open **Research** to browse Eastmoney reports by date. Click a linked title
to open its PDF in a new tab. **Refresh** adds new reports and fills missing
PDF links while keeping previous reports in SQLite.
Open **Market Links** for Tonghuashun, Xueqiu and TradingView in new tabs.
TradingView opens the public chart for the selected stock.
Links are generated from the stock code and need no refresh.

Open **Notes** and select **+ New Note** to write a plain-text title and body.
Click a title to read, edit or delete the note. Notes are stored in
`watchlists.sqlite3` and shared across all watchlists for the same stock.
Removing the stock leaves its notes intact. Confirming deletion of a note
removes it from every category.

Edit shared styles in `static/css/base.css`. Each template also loads its
own stylesheet, for example `templates/index.html` loads `static/css/index.css`.

## Market Sentiment

Open **Market Sentiment** below **Net Profit Gap Stocks**. Choose **Market Turnover**
or **Limit-Up Break Rate**, select a completed China trading date and click
**Refresh**. Opening a page reads saved history only. A successful refresh updates
just that date and indicator in `watchlists.sqlite3`.

Click **Fill gaps · Last 14 days** for one indicator or run
`uv run collect_sentiment.py` for both. The 14 calendar days end today
from 16:00 Shanghai time and yesterday before then. Collection skips weekends
and saved rows and continues past holidays. Use `uv run collect_sentiment.py --date 2026-12-21`
to refresh both indicators for a specific date. Historical coverage depends on the data source.
See [Linux scheduling](deploy/README.md) for automatic collection.
