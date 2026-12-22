import logging
import math
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


class MarketSentimentService:
    """Share daily market calculations between Flask and the scheduled collector."""

    INDICATORS = {"amount": "Market Turnover", "break-rate": "Limit-Up Break Rate"}

    def __init__(self, client, repository):
        """Use the supplied data client and history database."""
        self.client = client
        self.repository = repository

    @staticmethod
    def target_date(now=None):
        """Include today from 16:00 Shanghai time to avoid intraday totals."""
        zone = ZoneInfo("Asia/Shanghai")
        local = (now or datetime.now(zone)).astimezone(zone)
        if local.hour >= 16:
            return local.date()
        return local.date() - timedelta(days=1)

    def fill_gaps(self, indicator):
        """Check all 14 calendar days, continuing past holidays and saved dates."""
        end = self.target_date()
        saved = {row["date"] for row in self.history(indicator)}
        results = {}
        for offset in range(14):
            day = end - timedelta(days=offset)
            if day.weekday() >= 5 or day.isoformat() in saved:
                continue
            results[day] = self.refresh(indicator, day)
        return results

    def history(self, indicator):
        """Read saved data without making external requests."""
        if indicator == "amount":
            return self.repository.list_amounts()
        if indicator == "break-rate":
            return self.repository.list_break_rates()
        raise ValueError("Unknown indicator.")

    def refresh(self, indicator, day):
        """Update one day without overwriting saved history on missing or invalid data."""
        if indicator not in self.INDICATORS or day > self.target_date():
            raise ValueError("Invalid indicator or date.")
        if day.weekday() >= 5:
            return "weekend"
        try:
            if indicator == "amount":
                return self._update_amount(day)
            return self._update_break_rate(day)
        except Exception:
            logging.exception("Failed to update %s on %s", indicator, day)
            return "failed"

    def _amount(self, frame, column, label, value_column):
        """Select a single stock total, excluding funds, bonds and subtotals."""
        if frame.empty:
            return None
        values = frame.loc[frame[column].str.strip() == label, value_column]
        if len(values) != 1:
            raise ValueError("Expected one stock total.")
        value = float(str(values.iloc[0]).replace(",", ""))
        if not math.isfinite(value) or value < 0:
            raise ValueError("Invalid stock turnover.")
        return value

    def _update_amount(self, day):
        """Convert Shanghai's 100 million yuan units to match Shenzhen's yuan."""
        sh_frame, sz_frame = self.client.get_market_amounts(day)
        sh = self._amount(sh_frame, "单日情况", "成交金额", "股票")
        sz = self._amount(sz_frame, "证券类别", "股票", "成交金额")
        if not sh and not sz:
            return "empty"
        if not sh or not sz:
            return "incomplete"
        self.repository.save_amount(day, sh * 100_000_000, sz)
        return "updated"

    def _pool_codes(self, frame):
        """Reject missing or duplicate codes before counting either pool."""
        codes = frame["代码"].astype("string").str.strip()
        if codes.isna().any() or (codes == "").any() or codes.duplicated().any():
            raise ValueError("Missing or duplicate stock codes.")
        return set(codes)

    def _pool_counts(self, day):
        """Check both pools before counting distinct stocks."""
        closed, broken = self.client.get_limit_up_pools(day)
        if closed.empty or broken.empty:
            return 0, 0
        zt = self._pool_codes(closed)
        zb = self._pool_codes(broken)
        if zt & zb:
            raise ValueError("Overlapping limit-up pools.")
        return len(zt), len(zb)

    def _update_break_rate(self, day):
        """Retry inconsistent source data once before giving up."""
        try:
            closed, broken = self._pool_counts(day)
        except ValueError:
            closed, broken = self._pool_counts(day)
        if not closed or not broken:
            return "empty"
        rate = broken / (closed + broken)
        self.repository.save_break_rate(day, closed, broken, rate)
        return "updated"
