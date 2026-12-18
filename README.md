# Financial App Version 1

Run `uv run app.py` from this folder and open http://127.0.0.1:5000/.

Choose Year, Quarter and Gap gain order and click Apply. For example, 2025 Q3 with lowest gains first opens
`/?year=2025&quarter=0930&sort=asc`. To add data, put your UTF-8 JSON file in
`data/gapstocks/` and refresh. Edit `STOCK_FILE` in `app.py` and restart
only to change the default. Use `gapstock_YYYYMMDD.json`
with a quarter end of 0331, 0630, 0930 or 1231. Follow the supplied file's
array format, with text stock codes, ISO dates and numeric fractional gains.

Run `uv run pytest` for tests.

Click a company name for quarterly details. The back link keeps your filters.
