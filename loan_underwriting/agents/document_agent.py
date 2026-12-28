import re
from ..framework import kernel_function
from ..core.models import ApplicantRecord

class DocumentAgent:
    """Extracts application fields from structured JSON or simple text."""
    @kernel_function(description="Extract loan application fields into the shared applicant record.")
    def extract(self, application, record: ApplicantRecord):
        data = application if isinstance(application, dict) else self._parse_text(application)
        record.applicant_id = str(data.get("applicant_id") or "DEMO-001")
        record.applicant_name = str(data.get("applicant_name") or "Unknown Applicant")
        record.monthly_net_income = self._num(data.get("monthly_net_income"))
        record.existing_monthly_emis = self._num(data.get("existing_monthly_emis"))
        record.requested_amount = self._num(data.get("requested_amount"))
        if record.monthly_net_income is None:
            record.extraction_notes.append("Monthly net income is missing or invalid.")
        if record.existing_monthly_emis is None:
            record.existing_monthly_emis = 0.0
            record.extraction_notes.append("Existing EMIs omitted; demo assumes zero.")
        if record.requested_amount is None:
            record.extraction_notes.append("Requested amount is missing or invalid.")
        rate, months = self._num(data.get("annual_interest_rate")), self._num(data.get("tenure_months"))
        if rate is not None: record.annual_interest_rate = rate
        if months is not None and months.is_integer(): record.tenure_months = int(months)
        return "Document extraction completed."
    @staticmethod
    def _num(value):
        if value is None or value == "": return None
        try:
            n = float(str(value).replace(",", "").replace("₹", "").replace("INR", "").strip())
            return n if n >= 0 else None
        except (TypeError, ValueError): return None
    def _parse_text(self, text):
        patterns = {
            "monthly_net_income": r"(?:monthly\s+net\s+income|net\s+income|income)\s*(?:of|is|:)?\s*(?:INR|₹)?\s*([\d,]+(?:\.\d+)?)",
            "existing_monthly_emis": r"existing\s+(?:monthly\s+)?emis?\s*(?:of|is|:)?\s*(?:INR|₹)?\s*([\d,]+(?:\.\d+)?)",
            "requested_amount": r"(?:requests?|requested\s+(?:loan\s+)?amount|loan\s+amount)\s*(?:of|is|:)?\s*(?:INR|₹)?\s*([\d,]+(?:\.\d+)?)",
            "annual_interest_rate": r"([\d.]+)\s*(?:%|percent)\s*(?:annual\s+)?interest",
            "tenure_months": r"(\d+)\s*months?"
        }
        out = {}
        for key, pattern in patterns.items():
            m = re.search(pattern, text, re.I)
            if m: out[key] = m.group(1)
        return out
