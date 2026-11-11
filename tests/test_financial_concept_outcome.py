import pytest

from ai_intelligence_platform.domain import FinancialConceptOutcome
from ai_intelligence_platform.domain import FinancialConceptOutcomeStatus


@pytest.mark.parametrize(
    "status", [
        FinancialConceptOutcomeStatus.COLLECTED,
        FinancialConceptOutcomeStatus.PARTIALLY_COLLECTED
    ]
)
def test_financial_concept_outcome_valid_collected(status):
    outcome = FinancialConceptOutcome(
        concept="Revenue",
        status=status
    )

    assert isinstance(outcome, FinancialConceptOutcome)
    assert outcome.concept == "Revenue"
    assert outcome.status == status

@pytest.mark.parametrize("concept", [None, "", "   "])
def test_financial_concept_outcome_rejects_invalid_concept(concept):
    with pytest.raises(
        ValueError, 
        match="concept cannot be None or empty"
    ):
        FinancialConceptOutcome(
            concept=concept,
            status=FinancialConceptOutcomeStatus.COLLECTED
        )

def test_financial_concept_outcome_rejects_invalid_status():
    with pytest.raises(
        ValueError,
        match="status must be a valid FinancialConceptOutcomeStatus"
    ):
        FinancialConceptOutcome(
            concept="Revenue",
            status="collected"
        )
