from datetime import datetime


class CompanyService:
    """Provide the content for each company detail section."""

    SECTIONS = {
        "info": "Info",
        "shareholders": "Shareholders",
        "annual_reports": "Annual Reports",
        "research": "Research",
        "broker": "Broker Interface",
        "notes": "Notes",
    }

    def __init__(self, client, repository):
        """Use the injected client and local company cache."""
        self.client = client
        self.repository = repository

    def get_section(self, section, code):
        """Call only the method for the selected section."""
        methods = {
            "info": self.get_company_info,
            "shareholders": self.get_shareholders,
            "annual_reports": self.get_annual_reports,
            "research": self.get_research_reports,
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

        # Other data sources are still previews.
        return "unavailable"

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

    def get_shareholders(self, code):
        """Preview the company's largest shareholders."""
        # TODO: Retrieve the top ten shareholders from AKShare.
        return "This section will show the top 10 shareholders, shares held and ownership percentages."

    def get_annual_reports(self, code):
        """Preview annual filings by reporting year."""
        # TODO: Retrieve annual reports for this stock code.
        return "Annual filings will be listed by reporting year."

    def get_research_reports(self, code):
        """Preview research reports for this company."""
        # TODO: Retrieve research reports for this stock code.
        return "This section will list research reports by title, broker and publication date."

    def get_broker_info(self, code):
        """Preview the broker interface."""
        # TODO: Implement broker integration.
        return "Broker connections are planned for a later release."

    def get_notes(self, code):
        """Preview the user's research notes for this company."""
        # TODO: Load saved notes from NoteRepository.
        return "You will be able to write and review notes for this company here."
