import pytest

from broker_link_builder import BrokerLinkBuilder


@pytest.mark.parametrize("code, market", [
    ("605189", "SH"), ("900901", "SH"), ("002648", "SZ"),
    ("430047", "BJ"), ("830799", "BJ"), ("920019", "BJ"),
])
def test_market_urls(code, market):
    """Only Xueqiu uses the exchange prefix, including BJ for 92 codes."""
    builder = BrokerLinkBuilder(code)
    assert builder.get_ths_url() == f"https://stockpage.10jqka.com.cn/{code}/"
    assert builder.get_xueqiu_url() == f"https://xueqiu.com/S/{market}{code}"
    assert builder.get_tradingview_url() == f"https://www.tradingview.com/chart/?symbol={code}"
