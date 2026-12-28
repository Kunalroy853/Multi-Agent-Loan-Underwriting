from dataclasses import dataclass, field, asdict

@dataclass
class ApplicantRecord:
    applicant_id: str = "UNKNOWN"
    applicant_name: str = "Unknown Applicant"
    monthly_net_income: float | None = None
    existing_monthly_emis: float | None = None
    requested_amount: float | None = None
    annual_interest_rate: float = 10.5
    tenure_months: int = 60
    extraction_notes: list[str] = field(default_factory=list)
    emi: float | None = None
    total_monthly_obligations: float | None = None
    affordability_ratio: float | None = None
    affordability_verdict: str = "NOT_CHECKED"
    credit_status: str = "NOT_CHECKED"
    credit_flags: list[str] = field(default_factory=list)
    decision: str = "PENDING"
    reasons: list[str] = field(default_factory=list)
    counter_offer: dict | None = None
    def to_dict(self): return asdict(self)

@dataclass
class UnderwritingResult:
    applicant_id: str
    decision: str
    emi: float | None
    affordability_verdict: str
    affordability_ratio: float | None
    credit_status: str
    counter_offer: dict | None
    justification: str
    trace: list[str]
    def to_dict(self): return asdict(self)
