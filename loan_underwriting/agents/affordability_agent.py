from ..framework import kernel_function

class AffordabilityAgent:
    def __init__(self, cap=0.40): self.cap = cap
    @kernel_function(description="Check monthly debt obligations against the 40 percent income rule.")
    def assess(self, memory):
        a = memory.applicant
        if a.monthly_net_income is None or a.emi is None:
            a.affordability_verdict = "NOT_CHECKED"
            return a.affordability_verdict
        total = a.emi + (a.existing_monthly_emis or 0)
        ratio = total / a.monthly_net_income if a.monthly_net_income > 0 else float("inf")
        a.total_monthly_obligations = round(total, 2)
        a.affordability_ratio = round(ratio, 4) if ratio != float("inf") else None
        a.affordability_verdict = "PASS" if ratio <= self.cap else "FAIL"
        memory.log(f"Affordability worker: {a.affordability_verdict}; ratio={ratio:.2%}; cap={self.cap:.0%}.")
        return a.affordability_verdict
