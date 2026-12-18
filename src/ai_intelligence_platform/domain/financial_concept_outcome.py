from dataclasses import dataclass
from enum import Enum

class FinancialConceptOutcomeStatus(Enum):
    COLLECTED = "collected"
    PARTIALLY_COLLECTED = "partially_collected"
    NOT_FOUND = "not_found"
    NO_USABLE_OBSERVATIONS = "no_usable_observations"

@dataclass
class FinancialConceptOutcome:
    concept: str
    status: FinancialConceptOutcomeStatus

    def __post_init__(self):
        if self.concept is None or self.concept.strip() == "":
            raise ValueError("concept cannot be None or empty")
        if not isinstance(self.status, FinancialConceptOutcomeStatus):
            raise ValueError("status must be a valid FinancialConceptOutcomeStatus")
