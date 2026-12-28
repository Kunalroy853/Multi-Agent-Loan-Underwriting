import json
from pathlib import Path
from ..framework import kernel_function

class CreditHistoryAgent:
    def __init__(self, records_path): self.records_path = Path(records_path)
    @kernel_function(description="Check prior-record memory for configured credit red flags.")
    def check_history(self, memory):
        records = json.loads(self.records_path.read_text(encoding="utf-8"))
        flags = records.get(memory.applicant.applicant_id, {}).get("red_flags", [])
        memory.applicant.credit_flags = list(flags)
        memory.applicant.credit_status = "FLAGGED" if flags else "CLEAR"
        memory.log("Credit-history worker: " + ("red flags found." if flags else "no stored red flags."))
        return memory.applicant.credit_status
