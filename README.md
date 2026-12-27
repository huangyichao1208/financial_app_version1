# Financial Research App

A personal financial research application for tracking Chinese A-share stocks, analyzing company fundamentals, and monitoring market sentiment.

Built using:

- Backend: Python, Flask
- Frontend: HTML, CSS, JavaScript, Jinja2
- Database: SQLite
- Financial Data: AKShare
- Package Manager: uv
- Testing: pytest
- Task Scheduling: systemd timer

## Screenshots

| Watchlists | Net Profit Gap Stocks |
|:---:|:---:|
| ![Watchlists](docs/images/watchlists.png) | ![Gap Stocks](docs/images/gap-stocks.png) |
| **Company Information** | **Market Sentiment** |
| ![Company Info](docs/images/company-info.png) | ![Market Sentiment](docs/images/market-sentiment.png) |

## Features

- **Watchlists** — Create and manage personalized stock categories.
- **Net Profit Gap Stocks** — Filter quarterly records by YG (default), KB, BG or All and compare gap gains. Records without a source appear under YG.
- **Company Research** — View company profiles, shareholders, annual reports and research reports.
- **Market Links** — Access Tonghuashun, Xueqiu and TradingView.
- **Notes** — Create, edit and delete personal research notes.
- **Market Sentiment** — Track daily market turnover and limit-up break rates.

## Gap Stock Data

The Net Profit Gap Stocks page reads quarterly JSON files from [`data/gapstocks/`](data/gapstocks/).
See [gap_stock_json_extract](https://github.com/huangyichao1208/gap_stock_json_extract) for the code that collects the data and generates these files.

## PostgreSQL version
See [financial_app_version_PostgreSQL](https://github.com/huangyichao1208/financial_app_version_PostgreSQL) for the code that use the database version of PostgreSQL.

## Getting Started

In the project directory, you can run the following commands.

### `uv sync`

Installs the required dependencies and creates a virtual environment.

### `uv run financial_app_server.py`

Runs the application in development mode.

Open [http://localhost:5000](http://localhost:5000) to view it in your browser.

### `uv run pytest`

Runs the automated test suite.

### `uv run collect_sentiment.py`

Collects missing market sentiment data from the last 14 calendar days.

Automatic daily collection is available on Linux using systemd timers.

See the [deployment guide](deploy/README.md) for more information.

## Documentation

- [Requirements](docs/REQUIREMENTS.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Development Progress](docs/PROGRESS.md)