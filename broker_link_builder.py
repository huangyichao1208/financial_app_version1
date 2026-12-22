class BrokerLinkBuilder:
    """Build external market links for one six-digit stock code."""

    def __init__(self, code):
        """Keep the code as text to preserve leading zeros."""
        self.code = code

    def get_ths_url(self):
        """Open the stock's Tonghuashun quote page."""
        return f"https://stockpage.10jqka.com.cn/{self.code}/"

    def get_xueqiu_url(self):
        """Prefix the Xueqiu symbol with the exchange, checking 92 before 9."""
        if self.code.startswith(("4", "8", "92")):
            market = "BJ"
        elif self.code.startswith(("6", "9")):
            market = "SH"
        else:
            market = "SZ"
        return f"https://xueqiu.com/S/{market}{self.code}"

    def get_tradingview_url(self):
        """Open the public TradingView chart for the selected stock."""
        return f"https://www.tradingview.com/chart/?symbol={self.code}"
