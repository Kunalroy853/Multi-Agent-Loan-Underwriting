from dataclasses import dataclass, field
from .models import ApplicantRecord

@dataclass
class SharedApplicantMemory:
    applicant: ApplicantRecord
    trace: list[str] = field(default_factory=list)
    def log(self, message: str): self.trace.append(message)
