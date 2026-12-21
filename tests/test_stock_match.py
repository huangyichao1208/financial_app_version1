from unittest.mock import Mock

from akshare_client import AKShareClient
from stock_match import StockMatch


def test_local_match_first(tmp_path):
    """Prefer the latest local record and skip the external client."""
    old = tmp_path / "gapstock_20260331.json"
    new = tmp_path / "gapstock_20260630.json"
    old.write_text('[{"股票代码":"002648","股票简称":"Old name"}]', encoding="utf-8")
    new.write_text('[{"股票代码":"002648","股票简称":"卫星化学"}]', encoding="utf-8")
    client = Mock(spec=AKShareClient)
    matcher = StockMatch(tmp_path, client)

    assert matcher.find_stock("002648") == ("002648", "卫星化学")
    assert matcher.find_stock("卫星化学") == ("002648", "卫星化学")
    client.find_stock.assert_not_called()


def test_external_fallback(tmp_path):
    """Pass an unmatched query to the injected client exactly once."""
    client = Mock(spec=AKShareClient)
    client.find_stock.return_value = ("000123", "Example")
    matcher = StockMatch(tmp_path, client)

    assert matcher.find_stock("Example") == ("000123", "Example")
    client.find_stock.assert_called_once_with("Example")
