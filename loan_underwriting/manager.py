from .agents.document_agent import DocumentAgent
from .agents.emi_agent import EMIComputationAgent
from .agents.affordability_agent import AffordabilityAgent
from .agents.credit_history_agent import CreditHistoryAgent
from .agents.counter_offer_agent import CounterOfferAgent
from .core.memory import SharedApplicantMemory
from .core.models import ApplicantRecord, UnderwritingResult
from .framework import AgentFramework

class UnderwritingManager:
    """Manager-worker orchestrator: delegates, enforces stop rules, and owns final decision."""
    def __init__(self, prior_records_path, enable_counter_offer=True):
        self.document = DocumentAgent()
        self.emi = EMIComputationAgent()
        self.affordability = AffordabilityAgent()
        self.credit = CreditHistoryAgent(prior_records_path)
        self.counter = CounterOfferAgent()
        self.enable_counter_offer = enable_counter_offer
        self.framework = None
        try:
            self.framework = AgentFramework()
            for name, worker in [("document_agent", self.document), ("emi_agent", self.emi),
                ("affordability_agent", self.affordability), ("credit_history_agent", self.credit),
                ("counter_offer_agent", self.counter)]:
                self.framework.register(name, worker)
        except RuntimeError:
            pass  # deterministic direct execution remains available without installed SK

    def evaluate(self, application):
        memory = SharedApplicantMemory(ApplicantRecord())
        a = memory.applicant
        memory.log("Manager created shared applicant record.")
        self.document.extract(application, a)
        memory.log("Manager delegated extraction to Document Agent.")
        # Mandatory safety gate: missing income always halts; never infer or default it.
        if a.monthly_net_income is None:
            a.decision = "REFER"
            a.affordability_verdict = "NOT_CHECKED"
            a.reasons.append("Monthly net income missing or invalid.")
            memory.log("Manager halted: income missing; referred for manual review.")
            return self._result(memory)
        if a.monthly_net_income <= 0:
            a.decision = "REFER"
            a.affordability_verdict = "NOT_CHECKED"
            a.reasons.append("Monthly net income must be greater than zero.")
            memory.log("Manager halted: non-positive income.")
            return self._result(memory)
        if a.requested_amount is None or a.requested_amount <= 0:
            a.decision = "REFER"
            a.reasons.append("Requested amount missing or invalid.")
            memory.log("Manager halted: invalid requested amount.")
            return self._result(memory)
        self.emi.compute_emi(memory)
        self.affordability.assess(memory)
        self.credit.check_history(memory)
        if a.credit_status == "FLAGGED":
            a.decision = "DECLINE"
            a.reasons.extend(a.credit_flags)
        elif a.affordability_verdict == "FAIL":
            a.decision = "REFER"
            a.reasons.append("Total monthly obligations exceed 40% of net monthly income.")
            if self.enable_counter_offer: self.counter.propose(memory)
        else:
            a.decision = "SANCTION"
            a.reasons.append("Affordability passed and no configured prior-record flags were found.")
        memory.log(f"Manager finalized decision: {a.decision}.")
        return self._result(memory)

    def _result(self, memory):
        a = memory.applicant
        if a.decision == "REFER" and a.monthly_net_income is None:
            why = ("The application is referred because monthly net income is missing or invalid. "
                   "The workflow stopped before EMI and affordability calculations rather than assuming income. "
                   "Verified income documentation is required to continue.")
        elif a.decision == "REFER" and a.emi is None:
            why = "The application is referred because a required application field is missing or invalid; no reliable affordability conclusion can be produced."
        elif a.decision == "DECLINE":
            why = "The application is declined under the demo policy because the prior-record store contains configured red flags: " + "; ".join(a.credit_flags) + ". A real decision would require validated evidence and human review."
        else:
            ratio = f"{a.affordability_ratio:.2%}" if a.affordability_ratio is not None else "unavailable"
            if a.decision == "REFER":
                why = (f"The application is referred because the EMI of INR {a.emi:,.2f} plus existing EMIs of "
                       f"INR {(a.existing_monthly_emis or 0):,.2f} uses {ratio} of net income, above the 40% limit.")
                if a.counter_offer:
                    why += (f" A possible counter-offer is INR {a.counter_offer['amount']:,.0f} over "
                            f"{a.counter_offer['tenure_months']} months, with estimated EMI INR {a.counter_offer['estimated_emi']:,.2f}.")
            else:
                why = (f"The application is sanctioned under the demonstration rules. Reducing-balance EMI is "
                       f"INR {a.emi:,.2f}; combined monthly obligations use {ratio} of net income, within the 40% "
                       "limit, and no configured prior-record flags were found. This is not a real credit approval.")
        return UnderwritingResult(a.applicant_id, a.decision, a.emi, a.affordability_verdict,
                                  a.affordability_ratio, a.credit_status, a.counter_offer, why, memory.trace)
