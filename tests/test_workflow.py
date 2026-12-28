import unittest
from pathlib import Path
from loan_underwriting.manager import UnderwritingManager
ROOT = Path(__file__).resolve().parents[1]

class WorkflowTests(unittest.TestCase):
    def setUp(self): self.manager = UnderwritingManager(ROOT / "data" / "prior_records.json")
    def test_missing_income_halts(self):
        r = self.manager.evaluate({"applicant_id":"DEMO-002","requested_amount":500000})
        self.assertEqual(r.decision, "REFER"); self.assertIsNone(r.emi)
        self.assertEqual(r.affordability_verdict, "NOT_CHECKED")
    def test_sanction(self):
        r = self.manager.evaluate({"applicant_id":"DEMO-001","monthly_net_income":100000,"existing_monthly_emis":5000,"requested_amount":500000,"annual_interest_rate":10,"tenure_months":60})
        self.assertEqual(r.decision, "SANCTION"); self.assertEqual(r.affordability_verdict, "PASS")
    def test_credit_flag(self):
        r = self.manager.evaluate({"applicant_id":"DEMO-RED-FLAG","monthly_net_income":100000,"requested_amount":500000})
        self.assertEqual(r.decision, "DECLINE")
    def test_counter_offer(self):
        r = self.manager.evaluate({"applicant_id":"DEMO-002","monthly_net_income":30000,"existing_monthly_emis":9000,"requested_amount":1500000,"annual_interest_rate":12,"tenure_months":48})
        self.assertEqual(r.decision, "REFER"); self.assertIsNotNone(r.counter_offer)
if __name__ == "__main__": unittest.main()
