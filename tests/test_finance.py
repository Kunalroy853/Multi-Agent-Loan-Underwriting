import unittest
from loan_underwriting.core.finance import calculate_reducing_balance_emi, maximum_affordable_principal

class FinanceTests(unittest.TestCase):
    def test_zero_interest(self): self.assertEqual(calculate_reducing_balance_emi(120000, 0, 12), 10000)
    def test_emi(self): self.assertAlmostEqual(calculate_reducing_balance_emi(100000, 12, 12), 8884.88, places=2)
    def test_invalid(self):
        with self.assertRaises(ValueError): calculate_reducing_balance_emi(0, 10, 12)
    def test_counter_offer(self):
        amount = maximum_affordable_principal(50000, 5000, 12, 36, .4)
        self.assertLessEqual(calculate_reducing_balance_emi(amount, 12, 36) + 5000, 20000)
if __name__ == "__main__": unittest.main()
