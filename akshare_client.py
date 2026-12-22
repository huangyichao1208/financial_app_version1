import logging

import akshare as ak


class AKShareClient:
    """Read company records from AKShare without relying on Flask."""

    def get_profile(self, code):
        """Read the company name and addresses from CNInfo."""
        try:
            df = ak.stock_profile_cninfo(symbol=code)
        except Exception as error:
            logging.warning("CNInfo lookup failed for %s: %s", code, error)
            return None

        return self._first_record(df, code, "A股代码")

    def get_business(self, code):
        """Read the main business, product names and business scope from THS."""
        try:
            df = ak.stock_zyjs_ths(symbol=code)
        except Exception as error:
            logging.warning("THS lookup failed for %s: %s", code, error)
            return None

        return self._first_record(df, code, "股票代码")

    def _first_record(self, df, code, code_column):
        """Read the first record and check that it matches the requested code."""
        # Allow empty strings even in columns containing only missing numbers.
        df = df.astype(object).fillna("")
        data = df.to_dict("records")
        if not data:
            return {}

        record = data[0]
        for key, value in record.items():
            record[key] = str(value).strip()

        returned_code = record.get(code_column, "")
        if not returned_code or returned_code.zfill(6) != code:
            return {}

        return record

    def find_stock(self, code):
        """Try CNInfo first, then check the business information from THS."""
        profile = self.get_profile(code)
        if profile:
            name = profile.get("A股简称") or profile.get("公司名称")
            if name:
                return code, name

        # THS echoes the input code, so check for actual business data.
        business = self.get_business(code)
        if not business:
            return None

        if business.get("主营业务") or business.get("产品名称") or business.get("经营范围"):
            return code, business.get("股票简称") or "Name unavailable"
        return None

    def prefixed_code(self, code):
        """Add the exchange prefix required by Eastmoney."""
        if code.startswith(("4", "8", "92")):
            return "bj" + code
        if code.startswith(("6", "9")):
            return "sh" + code
        return "sz" + code

    def get_shareholders(self, code, report_period):
        """Read one quarter's top shareholders, returning an empty list on failure."""
        try:
            df = ak.stock_gdfx_top_10_em(
                symbol=self.prefixed_code(code), date=report_period
            )
            # Keep missing percentages distinct from a real zero.
            df = df.astype(object).where(df.notna(), None)
            records = df.to_dict("records")
        except Exception as error:
            logging.warning("Shareholder lookup failed for %s in %s: %s", code, report_period, error)
            return []

        return [row for row in records if row.get("股东名称")][:10]

    def get_annual_reports(self, code, start_date, end_date):
        """Read annual report announcements for one company from CNInfo."""
        try:
            df = ak.stock_zh_a_disclosure_report_cninfo(
                symbol=code,
                market="沪深京",
                category="年报",
                start_date=start_date,
                end_date=end_date,
            )
            records = df.astype(object).fillna("").to_dict("records")
        except Exception as error:
            logging.warning("Annual report lookup failed for %s: %s", code, error)
            return []

        reports = []
        for row in records:
            title = str(row.get("公告标题", "")).strip()
            if not title or str(row.get("代码", code)).zfill(6) != code:
                continue

            url = str(row.get("公告链接", "")).strip()
            if not url.startswith(("http://www.cninfo.com.cn/", "https://www.cninfo.com.cn/")):
                url = ""
            reports.append({
                "title": title,
                "date": str(row.get("公告时间", ""))[:10],
                "url": url,
            })
        return reports

    def get_research_reports(self, code):
        """Read Eastmoney research titles, institutions, dates and PDF links."""
        try:
            df = ak.stock_research_report_em(symbol=code)
            records = df.astype(object).fillna("").to_dict("records")
        except Exception as error:
            logging.warning("Research lookup failed for %s: %s", code, error)
            return []

        reports = []
        for row in records:
            title = str(row.get("报告名称", "")).strip()
            if not title or str(row.get("股票代码", code)).zfill(6) != code:
                continue

            url = str(row.get("报告PDF链接", "")).strip()
            if not url.startswith(("https://pdf.dfcfw.com/", "http://pdf.dfcfw.com/")):
                url = ""
            reports.append({
                "title": title,
                "institution": str(row.get("机构", "")).strip(),
                "date": str(row.get("日期", ""))[:10],
                "url": url,
            })
        return reports
