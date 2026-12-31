from decimal import Decimal
import os

import pytest
import requests

import ai_intelligence_platform.ingestion.sec as sec
from ai_intelligence_platform.domain import FinancialFact


def test_fetch_company_facts_from_sec(monkeypatch):
    captured_kwargs = {}

    def fake_response(*args, **kwargs):
        captured_kwargs.update(kwargs)
        return {
            "company_id": "123",
            "cik": "0000123456",
        }

    monkeypatch.setenv("SEC_CONTACT_EMAIL", "test@example.com")

    monkeypatch.setattr(
        sec,
        "get_source_response",
        fake_response,
    )

    cik = "123456"

    response = sec.fetch_company_facts_from_sec(cik)

    assert response == {
        "company_id": "123",
        "cik": "0000123456",
    }
    assert captured_kwargs["url"] == "https://data.sec.gov/api/xbrl/companyfacts/CIK{}.json".format(cik.zfill(10))
    assert captured_kwargs["headers"]["User-Agent"] == "ai-intelligence-platform test@example.com"

def test_fetch_company_facts_from_sec_missing_email(monkeypatch):
    monkeypatch.delenv("SEC_CONTACT_EMAIL", raising=False)

    def fail_if_called(*args, **kwargs):
        raise AssertionError("SEC request should not be made")

    monkeypatch.setattr(
        sec,
        "get_source_response",
        fail_if_called,
    )

    with pytest.raises(ValueError, match="SEC_CONTACT_EMAIL environment variable is required"):
        sec.fetch_company_facts_from_sec("123456")    

@pytest.mark.parametrize("email",["", "   ",])
def test_fetch_company_facts_from_sec_blank_email(monkeypatch, email):
    monkeypatch.setenv("SEC_CONTACT_EMAIL", email)

    def fail_if_called(*args, **kwargs):
        raise AssertionError("SEC request should not be made")

    monkeypatch.setattr(
        sec,
        "get_source_response",
        fail_if_called,
    )

    with pytest.raises(ValueError, match="SEC_CONTACT_EMAIL environment variable is required"):
        sec.fetch_company_facts_from_sec("123456")

def test_fetch_company_facts_from_sec_http_failure(monkeypatch):
    monkeypatch.setenv("SEC_CONTACT_EMAIL", "test@example.com")

    def fail_with_request_exception(*args, **kwargs):
        raise requests.exceptions.RequestException("Connection failed")

    monkeypatch.setattr(
        sec,
        "get_source_response",
        fail_with_request_exception,
    )

    with pytest.raises(sec.SECFetchCompanyFactsError, match="Could not retrieve company facts from SEC for CIK 0000123456") as exec_info:
        sec.fetch_company_facts_from_sec("123456")

    assert isinstance(exec_info.value.__cause__, requests.exceptions.RequestException)

server_error_response = requests.models.Response()
server_error_response.status_code = 503

not_found_response = requests.models.Response()
not_found_response.status_code = 404

@pytest.mark.parametrize(
    "error, expected",
    [
        (requests.exceptions.ConnectionError("Connection failed"), True),
        (requests.exceptions.HTTPError("Server error", response=server_error_response), True),
        (requests.exceptions.HTTPError("Not found", response=not_found_response), False),
        (requests.exceptions.HTTPError("No response"), False),
        (requests.exceptions.Timeout("Request timed out"), False),
    ]
)

def test_should_retry(error, expected):
    assert sec.should_retry(error) is expected

def test_should_retry_correct_callback(monkeypatch):
    captured_kwargs = {}

    def fake_response(*args, **kwargs):
        captured_kwargs.update(kwargs)
        return None

    monkeypatch.setenv("SEC_CONTACT_EMAIL", "test@example.com")

    monkeypatch.setattr(
        sec,
        "get_source_response",
        fake_response
    )

    response = sec.fetch_company_facts_from_sec("123456")

    assert captured_kwargs["should_retry"] is sec.should_retry    
    assert captured_kwargs["max_retries"] == sec.MAX_RETRIES
    assert captured_kwargs["retry_delay_seconds"] == sec.RETRY_DELAY_SECONDS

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

def test_extract_financial_facts_multiple_units_and_observations():
    company_id = "123"
    cik = "0000123456"
    requested_concepts = ["RevenueFromContractWithCustomerExcludingAssessedTax"]

    result = sec.extract_financial_facts(company_id, cik, sec_response, requested_concepts)

    assert len(result.facts) == 3
    assert all(isinstance(fact, FinancialFact) for fact in result.facts)
    assert len(result.failures) == 0
    assert len(result.concept_outcomes) == 1
    assert result.concept_outcomes[0].concept == "RevenueFromContractWithCustomerExcludingAssessedTax"
    assert result.concept_outcomes[0].status == sec.FinancialConceptOutcomeStatus.COLLECTED
    assert result.facts[0].value == Decimal("1000")
    assert result.facts[1].value == Decimal("1200")
    assert result.facts[2].value == Decimal("900")
    assert result.facts[0].unit == "USD"
    assert result.facts[1].unit == "USD"
    assert result.facts[2].unit == "EUR"

sec_response_partial = {
    "facts": {
        "us-gaap": {
            "RevenueFromContractWithCustomerExcludingAssessedTax": {
                "units": {
                    "USD": [],
                    "EUR": [
                        {"val": 900, "start": "2025-01-01", "end": "2025-12-31", "filed": "2026-01-25", "accn": "0000123456-26-000002", "form": "10-K", "fy": 2025}
                    ],
                }
            }
        }
    }
}

def test_extract_financial_facts_partial_usable_observations():
    company_id = "123"
    cik = "0000123456"
    requested_concepts = ["RevenueFromContractWithCustomerExcludingAssessedTax"]

    result = sec.extract_financial_facts(company_id, cik, sec_response_partial, requested_concepts)

    assert len(result.facts) == 1
    assert len(result.failures) == 0
    assert len(result.concept_outcomes) == 1
    assert result.concept_outcomes[0].status == sec.FinancialConceptOutcomeStatus.COLLECTED
    assert result.facts[0].value == Decimal("900")
    assert result.facts[0].unit == "EUR"

sec_response_empty = {
    "facts": {
        "us-gaap": {
            "RevenueFromContractWithCustomerExcludingAssessedTax": {
                "units": {
                    "USD": [],
                    "EUR": [],
                }
            }
        }
    }
}

def test_extract_financial_facts_no_usable_observations():
    company_id = "123"
    cik = "0000123456"
    requested_concepts = ["RevenueFromContractWithCustomerExcludingAssessedTax"]

    result = sec.extract_financial_facts(company_id, cik, sec_response_empty, requested_concepts)

    assert len(result.facts) == 0
    assert len(result.failures) == 0
    assert len(result.concept_outcomes) == 1
    assert result.concept_outcomes[0].status == sec.FinancialConceptOutcomeStatus.NO_USABLE_OBSERVATIONS


sec_response_not_found = {
    "facts": {
        "us-gaap": {
            "GrossIncome": {
                "units": {
                    "USD": [],
                    "EUR": [],
                }
            }
        }
    }
}

def test_extract_financial_facts_not_found():
    company_id = "123"
    cik = "0000123456"
    requested_concepts = ["RevenueFromContractWithCustomerExcludingAssessedTax"]

    result = sec.extract_financial_facts(company_id, cik, sec_response_not_found, requested_concepts)

    assert len(result.facts) == 0
    assert len(result.failures) == 1
    assert len(result.concept_outcomes) == 1
    assert result.concept_outcomes[0].status == sec.FinancialConceptOutcomeStatus.NOT_FOUND
    assert result.concept_outcomes[0].concept == "RevenueFromContractWithCustomerExcludingAssessedTax"
    assert result.failures[0].company_id == company_id
    assert result.failures[0].error_message == sec.FinancialCollectionErrorMessage.CONCEPT_NOT_FOUND
    assert result.failures[0].concept == "RevenueFromContractWithCustomerExcludingAssessedTax"

sec_response_partial_transformation_failure = {
    "facts": {
        "us-gaap": {
            "RevenueFromContractWithCustomerExcludingAssessedTax": {
                "units": {
                    "USD": [
                        {"val": 1000, "start": "2025-01-01", "end": "2025-12-31", "filed": "2026-01-15", "accn": "0000123456-26-000001", "form": "10-K", "fy": 2025},
                        {"val": 1200, "start": "2026-01-01", "end": "not-a-date", "filed": "2027-01-16", "accn": "0000123456-27-000001", "form": "10-K", "fy": 2026},
                    ],
                    "EUR": [
                        {"val": 900, "start": "2025-01-01", "end": "2025-12-31", "filed": "2026-01-25", "accn": "0000123456-26-000002", "form": "10-K", "fy": 2025}
                    ],
                }
            }
        }
    }
}

def test_extract_financial_facts_partial_transformation_failure():
    company_id = "123"
    cik = "0000123456"
    requested_concepts = ["RevenueFromContractWithCustomerExcludingAssessedTax"]

    result = sec.extract_financial_facts(company_id, cik, sec_response_partial_transformation_failure, requested_concepts)

    assert len(result.facts) == 2
    assert all(isinstance(fact, FinancialFact) for fact in result.facts)
    assert len(result.failures) == 1
    assert len(result.concept_outcomes) == 1
    assert result.concept_outcomes[0].concept == "RevenueFromContractWithCustomerExcludingAssessedTax"
    assert result.concept_outcomes[0].status == sec.FinancialConceptOutcomeStatus.PARTIALLY_COLLECTED
    assert result.failures[0].company_id == company_id
    assert result.failures[0].error_message == sec.FinancialCollectionErrorMessage.OBSERVATION_TRANSFORMATION_FAILED
    assert result.failures[0].concept == "RevenueFromContractWithCustomerExcludingAssessedTax"
    assert result.facts[0].value == Decimal("1000")
    assert result.facts[1].value == Decimal("900")

sec_response_total_transformation_failure = {
    "facts": {
        "us-gaap": {
            "RevenueFromContractWithCustomerExcludingAssessedTax": {
                "units": {
                    "USD": [
                        {"val": 1000, "start": "2025-01-01", "end": "not-a-date", "filed": "2026-01-15", "accn": "0000123456-26-000001", "form": "10-K", "fy": 2025},
                        {"val": 1200, "start": "2026-01-01", "end": "not-a-date", "filed": "2027-01-16", "accn": "0000123456-27-000001", "form": "10-K", "fy": 2026},
                    ],
                    "EUR": [
                        {"val": 900, "start": "2025-01-01", "end": "not-a-date", "filed": "2026-01-25", "accn": "0000123456-26-000002", "form": "10-K", "fy": 2025},
                    ],
                }
            }
        }
    }
}

def test_extract_financial_facts_total_transformation_failure():
    company_id = "123"
    cik = "0000123456"
    requested_concepts = ["RevenueFromContractWithCustomerExcludingAssessedTax"]

    result = sec.extract_financial_facts(company_id, cik, sec_response_total_transformation_failure, requested_concepts)

    assert len(result.facts) == 0
    assert len(result.failures) == 3
    assert len(result.concept_outcomes) == 1
    assert all(
    failure.company_id == company_id
    and failure.error_message == sec.FinancialCollectionErrorMessage.OBSERVATION_TRANSFORMATION_FAILED
    and failure.concept == "RevenueFromContractWithCustomerExcludingAssessedTax"
    for failure in result.failures
)