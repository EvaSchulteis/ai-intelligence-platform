'''
to test:
2. sec request failure: verify that the function returns a financialcollectionresults containing one SEC_REQUEST_FAILED failure
'''

from datetime import date
from decimal import Decimal

from ai_intelligence_platform.domain import (
    FinancialCollectionResult,
    FinancialConceptOutcome,
    FinancialConceptOutcomeStatus,
    FinancialFact,
)

from ai_intelligence_platform.domain.financial_collection_failure import FinancialCollectionErrorMessage
from ai_intelligence_platform.ingestion import sec_collection
from ai_intelligence_platform.ingestion.sec import SECFetchCompanyFactsError


sec_response = {
    "facts": {
        "us-gaap": {
            "RevenueFromContractWithCustomerExcludingAssessedTax": {
                "units": {
                    "USD": [
                        {"val": 1000, "start": "2025-01-01", "end": "2025-12-31", "filed": "2026-01-15", "accn": "0000123456-26-000001", "form": "10-K", "fy": 2025},
                        {"val": 1200, "start": "2026-01-01", "end": "2026-12-31", "filed": "2027-01-16", "accn": "0000123456-27-000001", "form": "10-K", "fy": 2026},
                    ],
                    "EUR": [
                        {"val": 900, "start": "2025-01-01", "end": "2025-12-31", "filed": "2026-01-25", "accn": "0000123456-26-000002", "form": "10-K", "fy": 2025}
                    ],
                }
            }
        }
    }
}

def mock_sec_collection_dependencies(monkeypatch):
    def fake_fetch_company_facts(*args, **kwargs):
        return sec_response

    monkeypatch.setattr(
        sec_collection,
        "fetch_company_facts_from_sec",
        fake_fetch_company_facts,
    )

    received_args = {}

    def fake_extract_financial_facts(company_id, cik, sec_response, requested_concepts):
        
        received_args.update({
            "company_id": company_id,
            "cik": cik,
            "sec_response": sec_response,
            "requested_concepts": requested_concepts,
        })
        
        return FinancialCollectionResult(
            facts=[
                FinancialFact(
                    company_id="123",
                    cik="0000123456",
                    concept="RevenueFromContractWithCustomerExcludingAssessedTax",
                    value=Decimal("1000"),
                    unit="USD",
                    period_start=date(2025, 1, 1),
                    period_end=date(2025, 12, 31),
                    filed_at=date(2026, 1, 15),
                    accession_number="0000123456-26-000001",
                    frame=None,
                    fiscal_year=2025,
                    fiscal_period=None,
                    form="10-K"
                ),
                FinancialFact(
                    company_id="123",
                    cik="0000123456",
                    concept="RevenueFromContractWithCustomerExcludingAssessedTax",
                    value=Decimal("1200"),
                    unit="USD",
                    period_start=date(2026, 1, 1),
                    period_end=date(2026, 12, 31),
                    filed_at=date(2027, 1, 16),
                    accession_number="0000123456-27-000001",
                    frame=None,
                    fiscal_year=2026,
                    fiscal_period=None,
                    form="10-K"
                ),
                FinancialFact(
                    company_id="123",
                    cik="0000123456",
                    concept="RevenueFromContractWithCustomerExcludingAssessedTax",
                    value=Decimal("900"),
                    unit="EUR",
                    period_start=date(2025, 1, 1),
                    period_end=date(2025, 12, 31),
                    filed_at=date(2026, 1, 25),
                    accession_number="0000123456-26-000002",
                    frame=None,
                    fiscal_year=2025,
                    fiscal_period=None,
                    form="10-K"
                ),
            ], 
            failures=[], 
            concept_outcomes=[FinancialConceptOutcome(
                concept="RevenueFromContractWithCustomerExcludingAssessedTax", 
                status=FinancialConceptOutcomeStatus.COLLECTED,)
            ]
        )

    monkeypatch.setattr(
        sec_collection,
        "extract_financial_facts",
        fake_extract_financial_facts,
    )

    return received_args



def test_successful_collection(monkeypatch):
    received_args = mock_sec_collection_dependencies(monkeypatch)
    
    result = sec_collection.collect_sec_data(
        company_id="123",
        cik="0000123456",
        requested_concepts=["RevenueFromContractWithCustomerExcludingAssessedTax"],
    )   

    assert received_args["company_id"] == "123"
    assert received_args["cik"] == "0000123456"
    assert received_args["sec_response"] is sec_response
    assert received_args["requested_concepts"] == ["RevenueFromContractWithCustomerExcludingAssessedTax"]
    assert isinstance(result, FinancialCollectionResult)
    assert len(result.facts) == 3
    assert len(result.failures) == 0
    assert len(result.concept_outcomes) == 1

def fake_fetch_company_facts_failure(cik):
    raise SECFetchCompanyFactsError(
        f"Could not retrieve company facts from SEC for CIK {cik}"
    )   

def test_sec_request_failure(monkeypatch):
    monkeypatch.setattr(
        sec_collection,
        "fetch_company_facts_from_sec",
        fake_fetch_company_facts_failure,
    )

    def fail_if_extraction_called(*args, **kwargs):
        raise AssertionError("Extraction should not be called when the SEC request fails")

    monkeypatch.setattr(
        sec_collection,
        "extract_financial_facts",
        fail_if_extraction_called,
    )

    result = sec_collection.collect_sec_data(
            company_id="123",
            cik="0000123456",
            requested_concepts=["RevenueFromContractWithCustomerExcludingAssessedTax"],
    )

    assert len(result.facts) == 0
    assert len(result.failures) == 1
    assert len(result.concept_outcomes) == 0
    assert result.failures[0].company_id == "123"
    assert result.failures[0].error_message == FinancialCollectionErrorMessage.SEC_REQUEST_FAILED
    assert result.failures[0].concept is None
    assert isinstance(result, FinancialCollectionResult)
