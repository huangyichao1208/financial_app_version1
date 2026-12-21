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


def test_custom_category_persistence(tmp_path):
    """Keep existing memberships and empty custom lists when reopening SQLite."""
    path = tmp_path / "watchlists.sqlite3"
    repository = WatchlistRepository(path)
    repository.save_stock("resources", "002648", "卫星化学")
    category = repository.add_category("新能源")
    reopened = WatchlistRepository(path)
    assert reopened.list_categories()[category] == "新能源"
    assert reopened.list_stocks(category) == []
    assert reopened.get_stock("resources", "002648")["name"] == "卫星化学"


def test_delete_and_recreate_category(tmp_path):
    """Reusing a deleted name creates a new list without the old memberships."""
    path = tmp_path / "watchlists.sqlite3"
    repository = WatchlistRepository(path)
    category = repository.add_category("Tech")
    repository.save_stock(category, "002648", "卫星化学")
    assert repository.delete_category(category)

    reopened = WatchlistRepository(path)
    assert category not in reopened.list_categories()
    assert reopened.list_stocks(category) == []
    new_category = reopened.add_category("Tech")
    assert new_category != category
    assert reopened.list_stocks(new_category) == []
