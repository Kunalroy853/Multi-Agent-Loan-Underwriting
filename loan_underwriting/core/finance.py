def calculate_reducing_balance_emi(principal: float, annual_rate_percent: float, tenure_months: int) -> float:
    if principal <= 0: raise ValueError("Principal must be greater than zero.")
    if annual_rate_percent < 0: raise ValueError("Interest rate cannot be negative.")
    if tenure_months <= 0: raise ValueError("Tenure must be positive.")
    r = annual_rate_percent / 1200
    if r == 0: return round(principal / tenure_months, 2)
    factor = (1 + r) ** tenure_months
    return round(principal * r * factor / (factor - 1), 2)

def maximum_affordable_principal(income, existing_emis, annual_rate, months, cap=0.40):
    budget = income * cap - existing_emis
    if budget <= 0: return 0.0
    r = annual_rate / 1200
    if r == 0: amount = budget * months
    else:
        f = (1 + r) ** months
        amount = budget * (f - 1) / (r * f)
    return float(max(0, int(amount)))
