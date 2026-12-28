from ..framework import kernel_function
from ..core.finance import maximum_affordable_principal, calculate_reducing_balance_emi

class CounterOfferAgent:
    def __init__(self, cap=0.40): self.cap = cap
    @kernel_function(description="Find the largest affordable principal at the requested tenure.")
    def propose(self, memory):
        a = memory.applicant
        if a.monthly_net_income is None: return None
        amount = maximum_affordable_principal(a.monthly_net_income, a.existing_monthly_emis or 0,
                                              a.annual_interest_rate, a.tenure_months, self.cap)
        if amount <= 0: return None
        a.counter_offer = {"type": "LARGEST_AFFORDABLE_AMOUNT", "amount": amount,
                           "tenure_months": a.tenure_months,
                           "estimated_emi": calculate_reducing_balance_emi(amount, a.annual_interest_rate, a.tenure_months)}
        memory.log(f"Counter-offer worker proposed INR {amount:,.0f}.")
        return a.counter_offer
