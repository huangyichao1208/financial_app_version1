from datetime import date, datetime

from broker_link_builder import BrokerLinkBuilder
from gap_stock_repository import GapStockRepository


class CompanyService:
    """Provide the content for each company detail section."""

    SECTIONS = {
        "info": "Info",
        "shareholders": "Shareholders",
        "annual_reports": "Annual Reports",
        "research": "Research",
        "broker": "Market Links",
        "notes": "Notes",
    }

    REFRESHABLE_SECTIONS = ("info", "shareholders", "annual_reports", "research")

    def __init__(self, client, repository):
        """Use the injected client and local company cache."""
        self.client = client
        self.repository = repository

    def get_section(self, section, code, fetch_if_missing=True):
        """Call only the method for the selected section."""
        if section == "info":
            return self.get_company_info(code, fetch_if_missing)
        if section == "shareholders":
            return self.get_shareholders(code, fetch_if_missing)

        if section == "annual_reports":
            return self.get_annual_reports(code, fetch_if_missing)

        if section == "research":
            return self.get_research_reports(code, fetch_if_missing)

        methods = {
            "broker": self.get_broker_info,
            "notes": self.get_notes,
        }
        return methods[section](code)

    def get_company_info(self, code, fetch_if_missing=True):
        """Read SQLite first and fetch only when no profile has been saved."""
        info = self.repository.get_info(code)
        if info is None and fetch_if_missing:
            self.refresh_company_info(code)
            info = self.repository.get_info(code)

        info = info or {}
        return {
            "fields": {
                "Main Business": info.get("main_business"),
                "Product Names": info.get("product_names"),
                "Business Scope": info.get("business_scope"),
                "Registered Address": info.get("registered_address"),
                "Office Address": info.get("office_address"),
            },
            "fetched_at": info.get("fetched_at"),
            "partial": info.get("partial"),
        }

    def refresh_section(self, section, code):
        """Refresh only the selected section and report its status."""
        if section == "info":
            return "updated" if self.refresh_company_info(code) else "failed"

        if section == "shareholders":
            return "updated" if self.refresh_shareholders(code) else "failed"

        if section == "annual_reports":
            return "updated" if self.refresh_annual_reports(code) else "failed"

        if section == "research":
            return "updated" if self.refresh_research_reports(code) else "failed"

        raise ValueError("This section does not support refresh.")

    def refresh_company_info(self, code):
        """Fetch both sources and keep the old profile if neither returns data."""
        business = self.client.get_business(code) or {}
        profile = self.client.get_profile(code) or {}
        fields = {
            "main_business": business.get("主营业务") or None,
            "product_names": business.get("产品名称") or None,
            "business_scope": business.get("经营范围") or None,
            "registered_address": profile.get("注册地址") or None,
            "office_address": profile.get("办公地址") or None,
        }
        if not any(fields.values()):
            return False

        self.repository.save_info({
            **fields,
            "code": code,
            "fetched_at": datetime.now().isoformat(timespec="seconds"),
            "partial": not all(fields.values()),
        })
        return True

    def period_candidates(self, today=None):
        """List completed quarters in the current year and five previous years."""
        today = today or date.today()
        periods = []
        for year in range(today.year, today.year - 6, -1):
            for quarter in reversed(GapStockRepository.QUARTERS):
                period = f"{year}{quarter}"
                if period <= today.strftime("%Y%m%d"):
                    periods.append(period)
        return periods

    def refresh_shareholders(self, code):
        """Stop at the first nonempty report and never downgrade the saved period."""
        saved = self.repository.get_shareholders(code)
        for period in self.period_candidates():
            if saved and period < saved["report_period"]:
                break
            records = self.client.get_shareholders(code, period)
            if records:
                fetched_at = datetime.now().isoformat(timespec="seconds")
                self.repository.save_shareholders(code, period, records, fetched_at)
                return True
        return False

    def get_shareholders(self, code, fetch_if_missing=True):
        """Use the cached report unless this stock has no saved shareholders."""
        report = self.repository.get_shareholders(code)
        if report is None and fetch_if_missing:
            self.refresh_shareholders(code)
            report = self.repository.get_shareholders(code)
        if report is None:
            return {}

        period = report["report_period"]
        report["period_label"] = f"{period[:4]}-{period[4:6]}-{period[6:]}"
        for row in report["records"]:
            row["remark"] = self.shareholder_remark(row)
        return report

    def shareholder_remark(self, row):
        """Use the provider's change label or the sign of the change ratio."""
        if row.get("增减") == "新进":
            return "New"
        if row.get("增减") == "不变":
            return "Unchanged"
        change = row.get("变动比率")
        if change is None:
            return "—"
        if change == 0:
            return "Unchanged"
        return "Increased" if change > 0 else "Decreased"

    def get_annual_reports(self, code, fetch_if_missing=True):
        """Read saved filings first and fetch only on a cache miss."""
        reports = self.repository.get_annual_reports(code)
        if reports is None and fetch_if_missing:
            self.refresh_annual_reports(code)
            reports = self.repository.get_annual_reports(code)
        return reports or {}

    def refresh_annual_reports(self, code):
        """Save the newest announcements first and keep the cache on failure."""
        today = date.today()
        start_date = f"{today.year - 5}0101"
        end_date = today.strftime("%Y%m%d")
        reports = self.client.get_annual_reports(code, start_date, end_date)
        if not reports:
            return False

        reports.sort(key=lambda report: report["date"], reverse=True)
        fetched_at = datetime.now().isoformat(timespec="seconds")
        self.repository.save_annual_reports(code, reports, fetched_at)
        return True

    def get_research_reports(self, code, fetch_if_missing=True):
        """Load cached research or fetch it on the first visit."""
        reports = self.repository.get_research_reports(code)
        if reports is None and fetch_if_missing:
            self.refresh_research_reports(code)
            reports = self.repository.get_research_reports(code)
        return reports or {}

    def refresh_research_reports(self, code):
        """Save new research without clearing the cache on an empty response."""
        reports = self.client.get_research_reports(code)
        if not reports:
            return False

        fetched_at = datetime.now().isoformat(timespec="seconds")
        self.repository.save_research_reports(code, reports, fetched_at)
        return True

    def get_broker_info(self, code):
        """Build market links locally without fetching external data."""
        builder = BrokerLinkBuilder(code)
        return {
            "ths": builder.get_ths_url(),
            "xueqiu": builder.get_xueqiu_url(),
            "tradingview": builder.get_tradingview_url(),
        }

    def get_notes(self, code):
        """Preview the user's research notes for this company."""
        # TODO: Load saved notes from NoteRepository.
        return "You will be able to write and review notes for this company here."
