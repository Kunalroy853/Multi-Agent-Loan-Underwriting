from ..framework import kernel_function
from ..core.finance import calculate_reducing_balance_emi

class EMIComputationAgent:
    @kernel_function(description="Calculate reducing-balance EMI deterministically.")
    def compute_emi(self, memory):
        a = memory.applicant
        if a.requested_amount is None: raise ValueError("Requested amount missing.")
        a.emi = calculate_reducing_balance_emi(a.requested_amount, a.annual_interest_rate, a.tenure_months)
        memory.log(f"EMI worker computed INR {a.emi:,.2f} monthly.")
        return a.emi
