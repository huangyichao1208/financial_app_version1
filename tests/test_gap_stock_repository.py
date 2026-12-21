from gap_stock_repository import GapStockRepository


def test_available_years(tmp_path):
    """Include the configured year and ignore files outside valid quarter ends."""
    repository = GapStockRepository(tmp_path / "gapstock_20260630.json")
    for date in ("20250331", "20250630", "20241231", "20230101"):
        (tmp_path / f"gapstock_{date}.json").write_text("[]")
    assert repository.default_year == "2026"
    assert repository.default_quarter == "0630"
    assert repository.get_available_years() == ["2026", "2025", "2024"]


def test_missing_and_empty_quarters(tmp_path):
    """Distinguish an absent file from an empty list."""
    path = tmp_path / "gapstock_20260630.json"
    repository = GapStockRepository(path)
    assert repository.load_stocks("2026", "0630") is None
    path.write_text("[]")
    assert repository.load_stocks("2026", "0630") == []


def test_quarter_detail_and_latest_match(tmp_path):
    """Keep historical names on detail pages and prefer the latest name for lookup."""
    old = tmp_path / "gapstock_20251231.json"
    new = tmp_path / "gapstock_20260331.json"
    old.write_text('[{"股票代码":"002648","股票简称":"Old"}]', encoding="utf-8")
    new.write_text('[{"股票代码":"002648","股票简称":"New"}]', encoding="utf-8")
    repository = GapStockRepository(new)
    assert repository.get_stock("2025", "1231", "002648")["股票简称"] == "Old"
    assert repository.get_stock("2025", "0630", "002648") is None
    assert repository.find_stock("002648") == ("002648", "New")
    assert repository.find_stock("Old") == ("002648", "Old")
