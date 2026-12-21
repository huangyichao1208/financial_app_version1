from unittest.mock import Mock

from akshare_client import AKShareClient
from gap_stock_repository import GapStockRepository
from stock_finder import StockFinder


def test_local_match_first(tmp_path):
    """Prefer the latest local record and skip the external client."""
    old = tmp_path / "gapstock_20260331.json"
    new = tmp_path / "gapstock_20260630.json"
    old.write_text('[{"股票代码":"002648","股票简称":"Old name"}]', encoding="utf-8")
    new.write_text('[{"股票代码":"002648","股票简称":"卫星化学"}]', encoding="utf-8")
    client = Mock(spec=AKShareClient)
    repository = GapStockRepository(tmp_path / "gapstock_20260630.json")
    finder = StockFinder(repository, client)

    assert finder.find_stock("002648") == ("002648", "卫星化学")
    assert finder.find_stock("卫星化学") == ("002648", "卫星化学")
    client.find_stock.assert_not_called()


def test_external_fallback(tmp_path):
    """Pass an unmatched query to the injected client exactly once."""
    client = Mock(spec=AKShareClient)
    client.find_stock.return_value = ("000123", "Example")
    repository = GapStockRepository(tmp_path / "gapstock_20260630.json")
    finder = StockFinder(repository, client)

    assert finder.find_stock("000123") == ("000123", "Example")
    client.find_stock.assert_called_once_with("000123")


def test_external_search_requires_six_digits(tmp_path):
    """Keep company names and invalid codes local."""
    client = Mock(spec=AKShareClient)
    repository = GapStockRepository(tmp_path / "gapstock_20260630.json")
    finder = StockFinder(repository, client)
    for query in ("Example", "12345", "1234567", "１２３４５６"):
        assert finder.find_stock(query) is None
    client.find_stock.assert_not_called()
