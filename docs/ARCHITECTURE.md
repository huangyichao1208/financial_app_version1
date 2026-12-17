# FR-01 — Single-quarter homepage

Flask handles GET / in app.py. Each request reads the configured local file, derives the reporting quarter from its filename and sorts the records in memory. Jinja renders a read-only HTML table. This keeps Roger's file as the sole data source and avoids a database or import step for one small list.

## FR-02 — Period selection

A GET form sends year and quarter as query parameters so the view can be bookmarked. Flask checks the year against discovered years and the quarter against the four quarter-end codes before constructing the filename. STOCK_FILE still sets the default period and data directory.
