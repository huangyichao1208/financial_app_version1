from pathlib import Path

from flask import Flask, abort, redirect, render_template, request, url_for

from akshare_client import AKShareClient
from company_profile_repository import CompanyProfileRepository
from company_service import CompanyService
from constants import CATEGORIES, COMPANY_SECTIONS, QUARTERS
from gap_stock_repository import GapStockRepository
from stock_finder import StockFinder
from watchlist_repository import WatchlistRepository

app = Flask(__name__)
app.config["DATABASE"] = Path(__file__).parent / "watchlists.sqlite3"
app.config["STOCK_FILE"] = Path(__file__).parent / "data/gapstocks/gapstock_20260630.json"


def get_gap_stock_repository():
    """Use the configured quarterly file to locate the gap stock lists."""
    return GapStockRepository(app.config["STOCK_FILE"])


def selected_period(repository):
    """Validate the filters shared by the quarterly list and company page."""
    years = repository.get_available_years()
    year = request.args.get("year", repository.default_year)
    quarter = request.args.get("quarter", repository.default_quarter)
    # if user types year in url manually, then codes below are necessary
    if year not in years or quarter not in QUARTERS:
        abort(400, "Invalid reporting period.")

    sort = request.args.get("sort", "desc")
    if sort not in ("asc", "desc"):
        abort(400, "Invalid sort order.")

    return year, quarter, sort, years


def get_watchlist_repository():
    """Use the current database path, including temporary paths in tests."""
    return WatchlistRepository(app.config["DATABASE"])

def get_saved_stock(category, code):
    """Require a saved watchlist entry before reading or refreshing its profile."""
    if category not in CATEGORIES:
        abort(404)
    stock = get_watchlist_repository().get_stock(category, code)
    if stock is None:
        abort(404)
    return stock    

def get_company_service():
    """Connect the company service to AKShare and the local database."""
    return CompanyService(AKShareClient(), CompanyProfileRepository(app.config["DATABASE"]))


# Both routes call index() with either the default category or the category from the URL.
@app.get("/")
@app.get("/watchlists/<category>")
def index(category="info_gap"):
    """Display My Watchlists with Information Gap as the default category."""
    if category not in CATEGORIES:
        abort(404)
    return render_template(
        "index.html",
        categories=CATEGORIES,
        category=category,
        stocks=get_watchlist_repository().list_stocks(category),
        missing=request.args.get("missing"),
    )


@app.get("/gap-stocks")
def gap_stocks():
    repository = get_gap_stock_repository()
    year, quarter, sort, years = selected_period(repository)
    stocks = repository.load_stocks(year, quarter)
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
    repository = get_gap_stock_repository()
    year, quarter, sort, _ = selected_period(repository)
    stock = repository.get_stock(year, quarter, code)
    if stock is None:
        abort(404, "Company not found in this reporting period.")

    return render_template(
        "company.html",
        stock=stock,
        categories=CATEGORIES,
        period=f"{year} {QUARTERS[quarter]}",
        year=year,
        quarter=quarter,
        sort=sort,
    )


@app.post("/watchlists/add")
def add_to_watchlist():
    category = request.form.get("category")
    if category not in CATEGORIES:
        abort(400, "Invalid watchlist.")

    query = request.form.get("stock_query", "").strip()
    finder = StockFinder(get_gap_stock_repository(), AKShareClient())
    match = finder.find_stock(query)

    if not match:
        return redirect(url_for("index", category=category, missing=query))

    code, name = match
    get_watchlist_repository().save_stock(category, code, name)
    return redirect(url_for("index", category=category))


@app.post("/watchlists/<category>/<code>/<section>/refresh")
def refresh_company_section(category, code, section):
    """Refresh the selected section and return to the same company and category."""
    get_saved_stock(category, code)
    if section not in COMPANY_SECTIONS or section == "notes":
        abort(404)

    status = get_company_service().refresh_section(section, code)
    return redirect(url_for("watchlist_info", category=category, code=code,
                            section=section, refresh=status))


@app.get("/watchlists/<category>/<code>/info")
def watchlist_info(category, code):
    """Show a saved company independently of the quarterly stock lists."""
    stock = get_saved_stock(category, code)
    section = request.args.get("section", "info")
    if section not in COMPANY_SECTIONS:
        abort(404)

    service = get_company_service()
    refresh = request.args.get("refresh")
    if section == "info" and refresh == "failed":
        # A failed POST must not trigger a second API call on redirect.
        content = service.get_company_info(code, fetch_if_missing=False)
    else:
        content = service.get_section(section, code)
    return render_template(
        "watchlist_info.html",
        content=content,
        refresh=refresh,
        sections=COMPANY_SECTIONS,
        section=section,
        stock=stock,
        category=category,
        category_name=CATEGORIES[category],
    )

@app.post("/watchlists/<category>/<code>/remove")
def remove_from_watchlist(category, code):
    if category not in CATEGORIES:
        abort(404)
    get_watchlist_repository().remove_stock(category, code)
    return redirect(url_for("index", category=category))


if __name__ == "__main__":
    app.run()
