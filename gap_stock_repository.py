import json


class GapStockRepository:
    """Read quarterly gap stock lists from the configured JSON directory."""

    SOURCES = {"yg": "YG", "kb": "KB", "bg": "BG", "all": "All"}

    QUARTERS = {
        "0331": "Q1",
        "0630": "Q2",
        "0930": "Q3",
        "1231": "Q4",
    }

    def __init__(self, default_file):
        """Derive the folder and default reporting period from STOCK_FILE."""
        self.folder = default_file.parent
        date = default_file.stem.removeprefix("gapstock_")
        self.default_year = date[:4]
        self.default_quarter = date[4:]

    def _periods(self):
        """List valid quarterly files by reporting period, newest first."""
        periods = []
        for path in self.folder.glob("gapstock_????????.json"):
            date = path.stem.removeprefix("gapstock_")
            if date.isdigit() and date[4:] in self.QUARTERS and path.is_file():
                periods.append((date[:4], date[4:]))
        return sorted(periods, reverse=True)

    def get_available_years(self):
        """Include the default year even if its file is missing."""
        years = {self.default_year}
        for year, quarter in self._periods():
            years.add(year)
        return sorted(years, reverse=True)

    def load_stocks(self, year, quarter, source="all"):
        """Filter quarterly records by source, keeping all sources for stock lookups."""
        path = self.folder / f"gapstock_{year}{quarter}.json"
        try:
            stocks = json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return None

        # Older quarterly files contain only YG records.
        for stock in stocks:
            stock.setdefault("来源", "yg")
        if source == "all":
            return stocks
        return [stock for stock in stocks if stock["来源"] == source]

    def get_stock(self, year, quarter, code):
        """Return the full record for a stock in one specific quarter."""
        for stock in self.load_stocks(year, quarter) or []:
            if stock["股票代码"] == code:
                return stock
        return None

    def find_stock(self, query):
        """Find a code or exact name across quarters, newest first."""
        for year, quarter in self._periods():
            for stock in self.load_stocks(year, quarter) or []:
                code = stock["股票代码"]
                name = stock["股票简称"]
                if query in (code, name):
                    return code, name
        return None
