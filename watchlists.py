import json

from flask import current_app

CATEGORIES = {
    "info_gap": "Information Gap",
    "resources": "Resource Companies",
    "national_champions": "National Champions",
    "recent_ipos": "Recent IPOs",
}


def find_stock(query, manual_name):
    """Match a six-digit code or exact company name, newest records first."""
    folder = current_app.config["STOCK_FILE"].parent
    for path in sorted(folder.glob("gapstock_????????.json"), reverse=True):
        for stock in json.loads(path.read_text(encoding="utf-8")):
            code = stock["股票代码"]
            name = stock["股票简称"]
            if query in (code, name):
                return code, name

    if len(query) == 6 and query.isascii() and query.isdigit() and manual_name:
        return query, manual_name
    return None
