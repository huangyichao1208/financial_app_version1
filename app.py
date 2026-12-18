import json
from pathlib import Path

from flask import Flask, abort, render_template, request

app = Flask(__name__)
app.config["STOCK_FILE"] = Path(__file__).parent / "data/gapstocks/gapstock_20260630.json"


QUARTERS = {"0331": "Q1", "0630": "Q2", "0930": "Q3", "1231": "Q4"}


@app.get("/")
def index():
    default_file = app.config["STOCK_FILE"]
    # .stem returns the file name without its final extension.
    date = default_file.stem.removeprefix("gapstock_")
    years = {date[:4]}
    # .parent returns the parent directory of the file path.
    # .glob() finds paths in the directory that match the specified pattern.
    for file in default_file.parent.glob("gapstock_????????.json"):
        stamp = file.stem.removeprefix("gapstock_")
        if stamp.isdigit() and stamp[4:] in QUARTERS:
            years.add(stamp[:4])

    year = request.args.get("year", date[:4])
    quarter = request.args.get("quarter", date[4:])
    # if user types year in url manually, then codes below are necessary
    if year not in years or quarter not in QUARTERS:
        abort(400, "Invalid reporting period.")

    sort = request.args.get("sort", "desc")
    if sort not in ("asc", "desc"):
        abort(400, "Invalid sort order.")

    path = default_file.parent / f"gapstock_{year}{quarter}.json"
    try:
        stocks = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        stocks = None
    else:
        # Python's stable sort keeps the newest date first when gains are equal.
        stocks.sort(key=lambda row: row["公告日期"], reverse=True)
        stocks.sort(key=lambda row: row["跳空涨幅"], reverse=(sort == "desc"))

    return render_template(
        "index.html",
        period=f"{year} {QUARTERS[quarter]}",
        years=sorted(years, reverse=True),
        quarters=QUARTERS,
        selected_year=year,
        selected_quarter=quarter,
        sort=sort,
        stocks=stocks,
    )


if __name__ == "__main__":
    app.run()
