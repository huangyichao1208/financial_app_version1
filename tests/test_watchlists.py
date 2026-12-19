import pytest

from app import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Keep test data separate from personal watchlists."""
    path = tmp_path / "gapstock_20260630.json"
    path.write_text("""[
      {"股票简称":"卫星化学","股票代码":"002648","公告日期":"2026-06-23","跳空涨幅":0.096}
    ]""", encoding="utf-8")
    monkeypatch.setitem(app.config, "STOCK_FILE", path)
    monkeypatch.setitem(app.config, "DATABASE", tmp_path / "test.sqlite3")
    return app.test_client()


def test_add_by_code_and_name(client):
    """Adding the same company twice keeps one row across requests."""
    assert 'value="002648"' in client.get("/company/002648").text
    for query in ("002648", "卫星化学"):
        response = client.post("/watchlists/add", data={
            "category": "resources", "stock_query": query,
        })
        assert response.location == "/watchlists/resources"

    html = app.test_client().get("/watchlists/resources").text
    assert html.count("<td>002648</td>") == 1
    assert "卫星化学" in html


def test_remove_from_one_category(client):
    """Removing one membership leaves other lists and the JSON record intact."""
    for category in ("resources", "info_gap"):
        client.post("/watchlists/add", data={
            "category": category, "stock_query": "002648",
        })

    page = client.post("/watchlists/resources/002648/remove", follow_redirects=True)
    assert "No companies" in page.text
    assert "<td>002648</td>" in client.get("/watchlists/info_gap").text
    assert client.get("/company/002648").status_code == 200


def test_manual_stock(client):
    """An unknown code needs a name before it can be saved."""
    data = {"category": "recent_ipos", "stock_query": "000123"}
    response = client.post("/watchlists/add", data=data, follow_redirects=True)
    assert "No match" in response.text
    assert "No companies" in response.text

    data["manual_name"] = "示例公司"
    response = client.post("/watchlists/add", data=data, follow_redirects=True)
    assert "示例公司" in response.text
    assert "<td>000123</td>" in response.text


def test_invalid_watchlist_requests(client):
    """Reject unknown categories, malformed codes and removal via GET."""
    assert client.get("/watchlists/unknown").status_code == 404
    assert client.post("/watchlists/add", data={"category": "unknown"}).status_code == 400
    assert client.get("/watchlists/info_gap/002648/remove").status_code == 405
    response = client.post("/watchlists/add", data={
        "category": "national_champions", "stock_query": "abc", "manual_name": "Test",
    }, follow_redirects=True)
    assert "No companies" in response.text