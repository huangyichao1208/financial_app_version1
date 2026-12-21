class CompanyService:
    """Provide the content for each company detail section."""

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

    def get_company_info(self, code):
        """Preview the company profile."""
        # TODO: Retrieve company information from AKShare.
        return "Industry, business activities and registered address will appear here."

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
