import json
from pathlib import Path

from flask import Flask, abort, redirect, render_template, request, url_for

import watchlists
from company_service import CompanyService
from watchlist_repository import WatchlistRepository

app = Flask(__name__)
app.config["DATABASE"] = Path(__file__).parent / "watchlists.sqlite3"
app.config["STOCK_FILE"] = Path(__file__).parent / "data/gapstocks/gapstock_20260630.json"


QUARTERS = {"0331": "Q1", "0630": "Q2", "0930": "Q3", "1231": "Q4"}


COMPANY_SECTIONS = {
    "info": "Info",
    "shareholders": "Shareholders",
    "annual_reports": "Annual Reports",
    "research": "Research",
    "broker": "Broker Interface",
    "notes": "Notes",
}


def selected_period():
    """Validate the list filters shared by both pages."""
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

    return year, quarter, sort, sorted(years, reverse=True)


def load_stocks(year, quarter):
    """Return the quarterly list, or None if the file is missing."""
    default_file = app.config["STOCK_FILE"]
    path = default_file.parent / f"gapstock_{year}{quarter}.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None


def get_watchlist_repository():
    """Use the current database path, including temporary paths in tests."""
    return WatchlistRepository(app.config["DATABASE"])


# Both routes call index() with either the default category or the category from the URL.
@app.get("/")
@app.get("/watchlists/<category>")
def index(category="info_gap"):
    """Display My Watchlists with Information Gap as the default category."""
    if category not in watchlists.CATEGORIES:
        abort(404)
    return render_template(
        "index.html",
        categories=watchlists.CATEGORIES,
        category=category,
        stocks=get_watchlist_repository().list_stocks(category),
        missing=request.args.get("missing"),
    )


@app.get("/gap-stocks")
def gap_stocks():
    year, quarter, sort, years = selected_period()
    stocks = load_stocks(year, quarter)
    if stocks:
        # Python's stable sort keeps the newest date first when gains are equal.
        stocks.sort(key=lambda row: row["公告日期"], reverse=True)
        stocks.sort(key=lambda row: row["跳空涨幅"], reverse=(sort == "desc"))

    return render_template(
        "gap_stocks.html",
        period=f"{year} {QUARTERS[quarter]}",
        years=years,
        quarters=QUARTERS,
        selected_year=year,
        selected_quarter=quarter,
        sort=sort,
        stocks=stocks,
    )


@app.get("/company/<code>")
def company(code):
    year, quarter, sort, _ = selected_period()
    stocks = load_stocks(year, quarter)
    for stock in stocks or []:
        if stock["股票代码"] == code:
            return render_template(
                "company.html",
                stock=stock,
                categories=watchlists.CATEGORIES,
                period=f"{year} {QUARTERS[quarter]}",
                year=year,
                quarter=quarter,
                sort=sort,
            )

    abort(404, "Company not found in this reporting period.")

@app.post("/watchlists/add")
def add_to_watchlist():
    category = request.form.get("category")
    if category not in watchlists.CATEGORIES:
        abort(400, "Invalid watchlist.")

    query = request.form.get("stock_query", "").strip()
    match = watchlists.find_stock(query)
    if not match:
    # TODO: Search using AKShareClient.
        pass

    if not match:
        return redirect(url_for("index", category=category, missing=query))

    code, name = match
    get_watchlist_repository().save_stock(category, code, name)
    return redirect(url_for("index", category=category))

@app.get("/watchlists/<category>/<code>/info")
def watchlist_info(category, code):
    """Show a saved company independently of the quarterly stock lists."""
    if category not in watchlists.CATEGORIES:
        abort(404)
    stock = get_watchlist_repository().get_stock(category, code)
    if stock is None:
        abort(404)

    section = request.args.get("section", "info")
    if section not in COMPANY_SECTIONS:
        abort(404)

    service = CompanyService()
    message = service.get_section(section, code)
    return render_template(
        "watchlist_info.html",
        message=message,
        sections=COMPANY_SECTIONS,
        section=section,
        stock=stock,
        category=category,
        category_name=watchlists.CATEGORIES[category],
    )

@app.post("/watchlists/<category>/<code>/remove")
def remove_from_watchlist(category, code):
    if category not in watchlists.CATEGORIES:
        abort(404)
    get_watchlist_repository().remove_stock(category, code)
    return redirect(url_for("index", category=category))


if __name__ == "__main__":
    app.run()
