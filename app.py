import json
from pathlib import Path

from flask import Flask, render_template

app = Flask(__name__)
app.config["STOCK_FILE"] = Path(__file__).parent / "data/gapstocks/gapstock_20260630.json"


@app.get("/")
def index():
    path = app.config["STOCK_FILE"]
    date = path.stem.removeprefix("gapstock_")
    quarter = {"0331": 1, "0630": 2, "0930": 3, "1231": 4}[date[4:]]
    period = f"{date[:4]} Q{quarter}"

    try:
        stocks = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return render_template("index.html", period=period, stocks=None)

    stocks.sort(key=lambda row: (row["跳空涨幅"], row["公告日期"]), reverse=True)
    return render_template("index.html", period=period, stocks=stocks)


if __name__ == "__main__":
    app.run()
