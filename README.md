# Multi-Agent Loan Underwriting System

Python classroom project using **Semantic Kernel** and a manager-worker delegation architecture.

## What it does
- Document Agent extracts income, existing EMIs, requested principal, rate and tenure from JSON or simple text.
- EMI Computation Agent calculates reducing-balance EMI with deterministic Python code.
- Affordability Agent checks `(new EMI + existing EMIs) / monthly net income <= 40%`.
- Credit-History Agent checks a local JSON prior-record store for red flags.
- Underwriting Manager delegates to workers, shares one applicant record, enforces stop conditions, and returns SANCTION / DECLINE / REFER with reasons.
- Counter-offer Agent proposes the largest affordable principal at the requested tenure.

**Important:** Missing income always causes an immediate REFER. The system never assumes income or calculates affordability without it.

## Setup
Python 3.10+ recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Run
```bash
python -m loan_underwriting --input examples/standard_application.json --trace
python -m loan_underwriting --input examples/missing_income.json
python -m loan_underwriting --input examples/unaffordable_application.json
python -m loan_underwriting --text "Monthly net income 65000, existing EMIs 5000, requests 1200000 at 10.5 percent interest for 60 months."
```

## Tests
```bash
python -m pytest -q
```

## Architecture
`UnderwritingManager` is the manager. Each specialist lives in its own module under `loan_underwriting/agents/`. `SharedApplicantMemory` stores the common applicant record and delegation trace. Workers are decorated with Semantic Kernel `@kernel_function` and registered as Kernel plugins when Semantic Kernel is installed. The demo requires no model API key: numerical computation and policy decisions remain deterministic and auditable.

## Decision policy
1. Missing / invalid / non-positive income -> REFER and halt.
2. Missing / invalid requested amount -> REFER and halt.
3. Configured hard prior-record red flag -> DECLINE.
4. Affordability fails -> REFER, with optional largest-affordable-amount counter-offer.
5. Otherwise -> SANCTION.

This is an educational prototype, not a production lending system. Real lending requires validated policy, secure verified data, audit logging, privacy controls, explainability, fairness testing, human review, and regulatory compliance.
