import pytest

from financial_app_server import app


@pytest.fixture
def stock_file(tmp_path, monkeypatch):
    path = tmp_path / "gapstock_20250331.json"
    # obj["name"] = value, change value use "setitem"
    monkeypatch.setitem(app.config, "STOCK_FILE", path)
    monkeypatch.setitem(app.config, "DATABASE", tmp_path / "test.sqlite3")
    return path


@pytest.mark.parametrize("url, order, codes", [
    ("/gap-stocks", "desc", ["300613", "301630", "002648"]),
    ("/gap-stocks?sort=asc", "asc", ["301630", "002648", "300613"]),
    ("/gap-stocks?sort=desc", "desc", ["300613", "301630", "002648"]),
])
def test_quarter_and_order(stock_file, url, order, codes):
    """Check the displayed quarter, percentage format, and stock order."""
    stock_file.write_text("""[
      {"股票简称":"甲","股票代码":"002648","公告日期":"2025-04-10","跳空涨幅":0.096},
      {"股票简称":"乙","股票代码":"300613","公告日期":"2025-04-01","跳空涨幅":0.156},
      {"股票简称":"丙","股票代码":"301630","公告日期":"2025-04-12","跳空涨幅":0.096}
    ]""", encoding="utf-8")

    html = app.test_client().get(url).get_data(as_text=True)
    assert "2025 Q1" in html
    assert "+9.60%" in html
    assert f'value="{order}" selected' in html
    first, second, third = codes
    assert html.index(first) < html.index(second) < html.index(third)


def test_missing(stock_file):
    """Check the message when the stock file is missing."""
    assert not stock_file.exists()
    assert b"No data source" in app.test_client().get("/gap-stocks").data


def test_empty(stock_file):
    """Check the message when the stock list is empty."""
    stock_file.write_text("[]")
    assert b"No companies" in app.test_client().get("/gap-stocks").data


def test_select_period(stock_file):
    """Check that Apply loads the chosen file and preserves the selection."""
    other = stock_file.with_name("gapstock_20240630.json")
    other.write_text("[]")
    client = app.test_client()
    assert b'2024</option>' in client.get("/gap-stocks").data
    html = client.get("/gap-stocks?year=2024&quarter=0630&sort=asc").get_data(as_text=True)
    assert "2024 Q2" in html
    assert 'value="asc" selected' in html
    assert 'value="2024" selected' in html
    assert 'value="0630" selected' in html
    assert "No companies" in html


def test_unavailable_quarter(stock_file):
    """Check that a missing quarter doesn't display the default list."""
    stock_file.write_text("[]")
    html = app.test_client().get("/gap-stocks?year=2025&quarter=0930").data
    assert b"2025 Q3" in html
    assert b"No data source" in html


def test_invalid_period(stock_file):
    """Reject a quarter code outside the four supported dates."""
    assert app.test_client().get("/gap-stocks?quarter=9999").status_code == 400


def test_invalid_sort(stock_file):
    """Reject an unsupported sort direction."""
    assert app.test_client().get("/gap-stocks?sort=unknown").status_code == 400


def test_watchlist_picker(stock_file):
    """Choose a watchlist directly from a filtered quarter without a detail page."""
    stock_file.write_text("""[
      {"股票简称":"甲","股票代码":"002648","公告日期":"2025-04-10","跳空涨幅":-0.096}
    ]""", encoding="utf-8")
    client = app.test_client()
    page = client.get("/gap-stocks?year=2025&quarter=0331&sort=asc").text
    assert "/company/" not in page
    assert 'value="002648" aria-haspopup="dialog"' in page
    assert 'action="/watchlists/add"' in page
    assert 'name="stock_query"' in page
    assert '<option value="resources">Resource Companies</option>' in page
    assert 'id="cancel"' in page
    assert "-9.60%" in page
    assert "No companies" in client.get("/watchlists/resources").text
