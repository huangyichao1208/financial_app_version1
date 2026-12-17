# Financial App Version 1

Run `uv run app.py` from this folder and open http://127.0.0.1:5000/.

To change quarters, place your UTF-8 JSON file in `data/gapstocks/` and edit
`STOCK_FILE` in `app.py`. Restart the app. Use `gapstock_YYYYMMDD.json`
with a quarter end of 0331, 0630, 0930 or 1231. Follow the supplied file's
array format, with text stock codes, ISO dates and numeric fractional gains.

Run `uv run pytest` for tests.
