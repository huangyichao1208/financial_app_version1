import pytest

from app import app


@pytest.fixture
def stock_file(tmp_path, monkeypatch):
    path = tmp_path / "gapstock_20250331.json"
    # obj["name"] = value, change value use "setitem"
    monkeypatch.setitem(app.config, "STOCK_FILE", path)
    return path


def test_quarter_and_order(stock_file):
    """Check the displayed quarter, percentage format, and stock order."""
    stock_file.write_text("""[
      {"股票简称":"甲","股票代码":"002648","公告日期":"2025-04-10","跳空涨幅":0.096},
      {"股票简称":"乙","股票代码":"300613","公告日期":"2025-04-01","跳空涨幅":0.156},
      {"股票简称":"丙","股票代码":"301630","公告日期":"2025-04-12","跳空涨幅":0.096}
    ]""", encoding="utf-8")

    html = app.test_client().get("/").get_data(as_text=True)
    assert "2025 Q1" in html
    assert "+9.60%" in html
    assert html.index("300613") < html.index("301630") < html.index("002648")


def test_missing(stock_file):
    """Check the message when the stock file is missing."""
    assert not stock_file.exists()
    assert b"No data source" in app.test_client().get("/").data


def test_empty(stock_file):
    """Check the message when the stock list is empty."""
    stock_file.write_text("[]")
    assert b"No companies" in app.test_client().get("/").data
