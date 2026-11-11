import pytest

from ai_intelligence_platform.domain import FinancialCollectionFailure
from ai_intelligence_platform.domain.financial_collection_failure import FinancialCollectionErrorMessage

"""
What I want to test:
2. Invalid construction of FinancialCollectionFailure with an invalid error_message.
"""

@pytest.mark.parametrize("concept", [None, "Revenue"])
def test_financial_collection_failure_success(concept):
    outcome = FinancialCollectionFailure(
        company_id="123",
        error_message=FinancialCollectionErrorMessage.SEC_REQUEST_FAILED,
        concept=concept
    )

    assert isinstance(outcome, FinancialCollectionFailure)
    assert outcome.company_id == "123"
    assert outcome.error_message == FinancialCollectionErrorMessage.SEC_REQUEST_FAILED
    assert outcome.concept == concept

def test_financial_collection_failure_rejects_invalid_company_id():    
    with pytest.raises(
        ValueError, 
        match="company_id cannot be None or empty"
    ):
        FinancialCollectionFailure(
            company_id=None,
            error_message=FinancialCollectionErrorMessage.SEC_REQUEST_FAILED,
            concept="Revenue"
        )

@pytest.mark.parametrize("error_message", [None, "", "   ", "invalid string"])
def test_financial_collection_failure_rejects_invalid_error_message(error_message):
    with pytest.raises(
        ValueError,
        match="error_message must be a valid FinancialCollectionErrorMessage"
    ):
        FinancialCollectionFailure(
            company_id="123",
            error_message=error_message,
            concept="Revenue"
        )

@pytest.mark.parametrize("concept", ["", "   "])
def test_financial_collection_failure_rejects_invalid_concept(concept):
    with pytest.raises(
        ValueError,
        match="concept cannot be empty if provided"
    ):
        FinancialCollectionFailure(
            company_id="123",
            error_message=FinancialCollectionErrorMessage.SEC_REQUEST_FAILED,
            concept=concept
        )
