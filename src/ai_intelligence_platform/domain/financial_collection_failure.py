from dataclasses import dataclass
from enum import Enum

class FinancialCollectionErrorMessage(Enum):
    SEC_REQUEST_FAILED = "SEC request failed"
    CONCEPT_NOT_FOUND = "Concept not found"
    NO_USABLE_OBSERVATIONS = "No usable observations"
    OBSERVATION_TRANSFORMATION_FAILED = "Observation transformation failed"

@dataclass
class FinancialCollectionFailure:
    company_id: str
    error_message: FinancialCollectionErrorMessage
    concept: str | None = None

    def __post_init__(self):
        if not self.company_id or not self.company_id.strip():
            raise ValueError("company_id cannot be None or empty")
        if not isinstance(self.error_message, FinancialCollectionErrorMessage):
            raise ValueError("error_message must be a valid FinancialCollectionErrorMessage")
        if self.concept is not None and not self.concept.strip():
            raise ValueError("concept cannot be empty if provided")
