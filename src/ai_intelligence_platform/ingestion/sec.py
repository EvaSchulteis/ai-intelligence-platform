import os
import requests

from datetime import datetime
from decimal import Decimal, InvalidOperation

from ai_intelligence_platform.domain.financial_collection_failure import FinancialCollectionErrorMessage, FinancialCollectionFailure
from ai_intelligence_platform.domain.financial_collection_result import FinancialCollectionResult
from ai_intelligence_platform.domain.financial_concept_outcome import FinancialConceptOutcomeStatus
from ai_intelligence_platform.ingestion.http import get_source_response
from ai_intelligence_platform.domain import SECFetchCompanyFactsError, FinancialFact, FinancialConceptOutcome


SEC_COMPANY_FACTS_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{}.json"
MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 2

def fetch_company_facts_from_sec(cik: str) -> dict:
    cik = cik.zfill(10)
    url = SEC_COMPANY_FACTS_URL.format(cik)

    contact_email = os.environ.get("SEC_CONTACT_EMAIL")

    if not contact_email or not contact_email.strip():
        raise ValueError("SEC_CONTACT_EMAIL environment variable is required")

    headers = {
        "User-Agent": f"ai-intelligence-platform {contact_email}",
    }

    try:
        sec_response = get_source_response(
            url=url,
            max_retries=MAX_RETRIES,
            retry_delay_seconds=RETRY_DELAY_SECONDS,
            should_retry=should_retry,
            headers=headers,
        )
    except requests.exceptions.RequestException as error:
        raise SECFetchCompanyFactsError(
            f"Could not retrieve company facts from SEC for CIK {cik}"
        ) from error

    return sec_response


def should_retry(error: requests.exceptions.RequestException) -> bool:
    if isinstance(error, requests.exceptions.ConnectionError):
        return True

    if isinstance(error, requests.exceptions.HTTPError):
        if error.response is None:
            return False

        if 500 <= error.response.status_code < 600:
            return True

    return False

def extract_financial_facts(
        company_id: str, 
        cik: str, 
        sec_response: dict, 
        requested_concepts: list[str]
    ) -> FinancialCollectionResult:
    
    facts = []
    failures = []
    concept_outcomes = []

    company_facts = sec_response["facts"]["us-gaap"]
    for concept in requested_concepts:
        if concept in company_facts:
            facts_before = len(facts)
            failures_before = len(failures)
            for unit, observations in company_facts[concept]["units"].items():
                for observation in observations:
                    try:
                        fact = transform_financial_fact(
                            company_id=company_id,
                            cik=cik,
                            concept=concept,
                            unit=unit,
                            observation=observation,
                        )
                        facts.append(fact)
                    except (ValueError, KeyError, InvalidOperation) as e:
                        failure = FinancialCollectionFailure(
                            company_id=company_id,
                            error_message=FinancialCollectionErrorMessage.OBSERVATION_TRANSFORMATION_FAILED,
                            concept=concept,
                        )
                        failures.append(failure)
                        continue
            facts_after = len(facts)
            failures_after = len(failures)
            if facts_after == facts_before:
                concept_outcome = FinancialConceptOutcome(
                    concept=concept,
                    status=FinancialConceptOutcomeStatus.NO_USABLE_OBSERVATIONS,
                )
            elif failures_after > failures_before:
                concept_outcome = FinancialConceptOutcome(
                    concept=concept,
                    status=FinancialConceptOutcomeStatus.PARTIALLY_COLLECTED,
                )
            else:
                concept_outcome = FinancialConceptOutcome(
                    concept=concept,
                    status=FinancialConceptOutcomeStatus.COLLECTED,
                )
            concept_outcomes.append(concept_outcome)
        else:
            concept_outcome = FinancialConceptOutcome(
                concept=concept,
                status=FinancialConceptOutcomeStatus.NOT_FOUND,
            )
            concept_outcomes.append(concept_outcome)
            failure = FinancialCollectionFailure(
                company_id=company_id,
                error_message=FinancialCollectionErrorMessage.CONCEPT_NOT_FOUND,
                concept=concept,
            )
            failures.append(failure)

    return FinancialCollectionResult(
        facts=facts,
        failures=failures,
        concept_outcomes=concept_outcomes,
    )

def transform_financial_fact(
    company_id: str,
    cik: str,
    concept: str,
    unit: str,
    observation: dict,
) -> FinancialFact:
    return FinancialFact(
        company_id=company_id,
        cik=cik,
        concept=concept,
        value=Decimal(str(observation["val"])),
        unit=unit,
        period_start=datetime.strptime(observation.get("start"), "%Y-%m-%d").date() if observation.get("start") else None,
        period_end=datetime.strptime(observation["end"], "%Y-%m-%d").date(),
        filed_at=datetime.strptime(observation["filed"], "%Y-%m-%d").date(),
        accession_number=observation["accn"],
        frame=observation.get("frame"),
        fiscal_year=observation.get("fy"),
        fiscal_period=observation.get("fp"),
        form=observation["form"],
    )