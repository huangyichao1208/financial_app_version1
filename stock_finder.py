class StockFinder:
    """Search local gap stocks before trying an external lookup."""

    def __init__(self, repository, client):
        """Use the supplied gap stock repository and financial data client."""
        self.repository = repository
        self.client = client

    def find_stock(self, query):
        """Return a (code, name) pair or None if both sources miss."""
        match = self.repository.find_stock(query)
        if match is None and len(query) == 6 and query.isascii() and query.isdigit():
            match = self.client.find_stock(query)
        return match
