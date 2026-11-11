from dataclasses import dataclass

from ai_intelligence_platform.domain import FinancialFact
from ai_intelligence_platform.domain import FinancialConceptOutcome
from ai_intelligence_platform.domain import FinancialCollectionFailure


@dataclass
class FinancialCollectionResult:
    facts: list[FinancialFact]
    failures: list[FinancialCollectionFailure]
    concept_outcomes: list[FinancialConceptOutcome]

    @property
    def fact_count(self) -> int:
        return len(self.facts)
    
    @property
    def failure_count(self) -> int:
        return len(self.failures)

    @property
    def concept_outcome_count(self) -> int:
        return len(self.concept_outcomes)

    def __post_init__(self) -> None:
        if not isinstance(self.facts, list):
            raise ValueError("facts must be a list")
        if not isinstance(self.failures, list):
            raise ValueError("failures must be a list")
        if not isinstance(self.concept_outcomes, list):
            raise ValueError("concept_outcomes must be a list")
        if all(isinstance(item, FinancialFact) for item in self.facts) is False:
            raise ValueError("All items in facts must be instances of FinancialFact")
        if all(isinstance(item, FinancialCollectionFailure) for item in self.failures) is False:
            raise ValueError("All items in failures must be instances of FinancialCollectionFailure")
        if all(isinstance(item, FinancialConceptOutcome) for item in self.concept_outcomes) is False:
            raise ValueError("All items in concept_outcomes must be instances of FinancialConceptOutcome")
        