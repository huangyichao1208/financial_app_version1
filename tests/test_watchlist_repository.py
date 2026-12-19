from watchlist_repository import WatchlistRepository


def test_update_and_reopen(tmp_path):
    """A second repository sees one updated row without needing Flask."""
    path = tmp_path / "watchlists.sqlite3"
    repository = WatchlistRepository(path)
    repository.save_stock("resources", "002648", "Old name")
    repository.save_stock("resources", "002648", "卫星化学")

    reopened = WatchlistRepository(path)
    rows = reopened.list_stocks("resources")
    assert len(rows) == 1
    assert rows[0]["code"] == "002648"
    assert rows[0]["name"] == "卫星化学"
