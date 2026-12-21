import json


class StockMatch:
    """Match a stock code or company name using local files first."""

    def __init__(self, folder, client):
        """Store the quarterly data folder and the external lookup client."""
        self.folder = folder
        self.client = client

    def find_stock(self, query):
        """Return a (code, name) pair or None if both sources miss."""
        match = self.find_stock_locally(query)
        if match is None:
            match = self.client.find_stock(query)
        return match

    def find_stock_locally(self, query):
        """Search quarterly JSON files from newest to oldest."""
        for path in sorted(self.folder.glob("gapstock_????????.json"), reverse=True):
            for stock in json.loads(path.read_text(encoding="utf-8")):
                code = stock["股票代码"]
                name = stock["股票简称"]
                if query in (code, name):
                    return code, name
        return None
