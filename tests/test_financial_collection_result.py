from datetime import date
from decimal import Decimal

import pytest

from ai_intelligence_platform.domain import FinancialCollectionResult
from ai_intelligence_platform.domain import FinancialFact
from ai_intelligence_platform.domain import FinancialCollectionFailure
from ai_intelligence_platform.domain import FinancialConceptOutcome
from ai_intelligence_platform.domain import FinancialCollectionErrorMessage
from ai_intelligence_platform.domain import FinancialConceptOutcomeStatus


def make_financial_fact():
    return FinancialFact(
        company_id="123",
            cik="0000123456",
            concept="Revenue",
            value=Decimal("1000.00"),
            unit="USD",
            period_start=date(2025, 1, 1),
            period_end=date(2025, 3, 31),
            filed_at=date(2025, 4, 17),
            accession_number="0000000000-25-000001",
            frame=None,
            fiscal_year=None,
            fiscal_period=None,
            form="10-Q",
        )

def make_financial_collection_failure():
    return FinancialCollectionFailure(
        company_id="123",
        error_message=FinancialCollectionErrorMessage.SEC_REQUEST_FAILED,
        concept="Revenue",
    )

def make_financial_concept_outcome():
    return FinancialConceptOutcome(
        concept="Revenue",
        status=FinancialConceptOutcomeStatus.COLLECTED,
    )

def test_financial_collection_result_valid_objects():

    result = FinancialCollectionResult(
        facts=[make_financial_fact()],
        failures=[make_financial_collection_failure()],
        concept_outcomes=[make_financial_concept_outcome()],
    )

    assert result.fact_count == 1
    assert result.failure_count == 1
    assert result.concept_outcome_count == 1

def test_financial_collection_result_empty_lists():
    result = FinancialCollectionResult(
        facts=[],
        failures=[],
        concept_outcomes=[],
    )

    assert result.fact_count == 0
    assert result.failure_count == 0
    assert result.concept_outcome_count == 0

def test_facts_string_invalid():
    with pytest.raises(ValueError, match="facts must be a list"):
        FinancialCollectionResult(
            facts="not a list",
            failures=[],
            concept_outcomes=[],
        )

def test_failures_string_invalid():
    with pytest.raises(ValueError, match="failures must be a list"):
        FinancialCollectionResult(
            facts=[],
            failures="not a list",
            concept_outcomes=[],
        )

def test_concept_outcomes_string_invalid():
    with pytest.raises(ValueError, match="concept_outcomes must be a list"):
        FinancialCollectionResult(
            facts=[],
            failures=[],
            concept_outcomes="not a list",
        )

def test_facts_list_object_invalid():
    with pytest.raises(ValueError, match="All items in facts must be instances of FinancialFact"):
        FinancialCollectionResult(
            facts=[make_financial_fact(), "not a FinancialFact"],
            failures=[],
            concept_outcomes=[],
        )

def test_failures_list_object_invalid():
    with pytest.raises(ValueError, match="All items in failures must be instances of FinancialCollectionFailure"):
        FinancialCollectionResult(
            facts=[],
            failures=[make_financial_collection_failure(), "not a FinancialCollectionFailure"],
            concept_outcomes=[],
        )

def test_concept_outcomes_list_object_invalid():
    with pytest.raises(ValueError, match="All items in concept_outcomes must be instances of FinancialConceptOutcome"):
        FinancialCollectionResult(
            facts=[],
            failures=[],
            concept_outcomes=[make_financial_concept_outcome(), "not a FinancialConceptOutcome"],
        )
