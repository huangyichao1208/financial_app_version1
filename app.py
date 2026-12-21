from pathlib import Path

from flask import Flask, abort, redirect, render_template, request, url_for

from akshare_client import AKShareClient
from company_profile_repository import CompanyProfileRepository
from company_service import CompanyService
from constants import COMPANY_SECTIONS, QUARTERS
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
    """Validate the quarterly list filters."""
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
    repository = get_watchlist_repository()
    categories = repository.list_categories()
    if category not in categories:
        abort(404)
    stock = repository.get_stock(category, code)
    if stock is None:
        abort(404)
    return stock, categories[category]

def get_company_service():
    """Connect the company service to AKShare and the local database."""
    return CompanyService(AKShareClient(), CompanyProfileRepository(app.config["DATABASE"]))


# Both routes call index() with either the default category or the category from the URL.
@app.get("/")
@app.get("/watchlists/<category>")
def index(category=None):
    """Open the requested list or the first remaining watchlist."""
    return render_watchlist(category)


def render_watchlist(category, error=None):
    """Keep the current watchlist visible if a new category name is invalid."""
    repository = get_watchlist_repository()
    categories = repository.list_categories()
    if category is None:
        category = list(categories)[0] if categories else None
    elif category not in categories:
        abort(404)
    return render_template(
        "index.html",
        categories=categories,
        error=error,
        category=category,
        stocks=repository.list_stocks(category) if category else [],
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
        categories=get_watchlist_repository().list_categories(),
    )


@app.post("/watchlists/new")
@app.post("/watchlists/<category>/new")
def create_watchlist(category=None):
    """Create a watchlist and open it immediately."""
    repository = get_watchlist_repository()
    if category is not None and category not in repository.list_categories():
        abort(404)
    try:
        new_category = repository.add_category(request.form.get("name", ""))
    except ValueError as error:
        return render_watchlist(category, str(error)), 400
    return redirect(url_for("index", category=new_category))


@app.post("/watchlists/<category>/delete")
def delete_watchlist(category):
    """Delete the selected list only after the user confirms."""
    if request.form.get("confirm") != "yes":
        abort(400, "Confirm watchlist deletion.")
    if not get_watchlist_repository().delete_category(category):
        abort(404)
    return redirect(url_for("index"))


@app.post("/watchlists/add")
def add_to_watchlist():
    category = request.form.get("category")
    repository = get_watchlist_repository()
    if category not in repository.list_categories():
        abort(400, "Invalid watchlist.")

    query = request.form.get("stock_query", "").strip()
    finder = StockFinder(get_gap_stock_repository(), AKShareClient())
    match = finder.find_stock(query)

    if not match:
        return redirect(url_for("index", category=category, missing=query))

    code, name = match
    repository.save_stock(category, code, name)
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
    stock, category_name = get_saved_stock(category, code)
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
        category_name=category_name,
    )

@app.post("/watchlists/<category>/<code>/remove")
def remove_from_watchlist(category, code):
    repository = get_watchlist_repository()
    if category not in repository.list_categories():
        abort(404)
    repository.remove_stock(category, code)
    return redirect(url_for("index", category=category))


if __name__ == "__main__":
    app.run()
