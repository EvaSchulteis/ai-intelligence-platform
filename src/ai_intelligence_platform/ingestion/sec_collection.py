from ai_intelligence_platform.domain import (
    FinancialCollectionResult,
    FinancialCollectionErrorMessage,
    FinancialCollectionFailure,
)

from ai_intelligence_platform.ingestion.sec import (
    extract_financial_facts, 
    fetch_company_facts_from_sec,
    SECFetchCompanyFactsError,
    )

def collect_sec_data(company_id: str, cik: str, requested_concepts: list[str]) -> FinancialCollectionResult:
    try:
        sec_response = fetch_company_facts_from_sec(cik)
        return extract_financial_facts(company_id, cik, sec_response, requested_concepts)
    except SECFetchCompanyFactsError:
        failures = [
            FinancialCollectionFailure(
                company_id=company_id,
                error_message=FinancialCollectionErrorMessage.SEC_REQUEST_FAILED,
            )
        ]
        return FinancialCollectionResult(facts=[], failures=failures, concept_outcomes=[])
