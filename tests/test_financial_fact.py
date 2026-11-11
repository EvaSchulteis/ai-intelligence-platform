import pytest
from decimal import Decimal
from datetime import date

from ai_intelligence_platform.domain import FinancialFact


def test_financial_fact_creation():
    fact = FinancialFact(
        company_id="123",
        cik="0000123456",
        concept="Revenue",
        value=Decimal("1000.00"),
        unit="USD",
        period_start=date(2023, 1, 1),
        period_end=date(2023, 12, 31),
        filed_at=date(2024, 1, 15),
        accession_number="0000123456-24-000001",
        frame=None,
        fiscal_year=2023,
        fiscal_period="Q4",
        form="10-K",
    )

    assert isinstance(fact, FinancialFact)

@pytest.mark.parametrize("company_id", [None, "", "   "])
def test_financial_fact_rejects_invalid_company_id(company_id):
    with pytest.raises(
        ValueError, 
        match="company_id cannot be None or empty"
    ):
        FinancialFact(
            company_id=company_id,
            cik="0000123456",
            concept="Revenue",
            value=Decimal("1000.00"),
            unit="USD",
            period_start=date(2023, 1, 1),
            period_end=date(2023, 12, 31),
            filed_at=date(2024, 1, 15),
            accession_number="0000123456-24-000001",
            frame=None,
            fiscal_year=2023,
            fiscal_period="Q4",
            form="10-K",
        )

@pytest.mark.parametrize("concept", [None, "", "   "])
def test_financial_fact_rejects_invalid_concept(concept):
    with pytest.raises(
        ValueError, 
        match="concept cannot be None or empty"
    ):
        FinancialFact(
            company_id="123",
            cik="0000123456",
            concept=concept,
            value=Decimal("1000.00"),
            unit="USD",
            period_start=date(2023, 1, 1),
            period_end=date(2023, 12, 31),
            filed_at=date(2024, 1, 15),
            accession_number="0000123456-24-000001",
            frame=None,
            fiscal_year=2023,
            fiscal_period="Q4",
            form="10-K",
        )

def test_financial_fact_rejects_invalid_period():
    with pytest.raises(
        ValueError, 
        match="period_start cannot be after period_end"
    ):
        FinancialFact(
            company_id="123",
            cik="0000123456",
            concept="Revenue",
            value=Decimal("1000.00"),
            unit="USD",
            period_start=date(2024, 1, 1),
            period_end=date(2023, 12, 31),
            filed_at=date(2024, 1, 15),
            accession_number="0000123456-24-000001",
            frame=None,
            fiscal_year=2023,
            fiscal_period="Q4",
            form="10-K",
        )

def test_financial_fact_allows_missing_period_start():
    fact = FinancialFact(
        company_id="123",
        cik="0000123456",
        concept="Revenue",
        value=Decimal("1000.00"),
        unit="USD",
        period_start=None,
        period_end=date(2023, 12, 31),
        filed_at=date(2024, 1, 15),
        accession_number="0000123456-24-000001",
        frame=None,
        fiscal_year=2023,
        fiscal_period="Q4",
        form="10-K",
    )
    assert isinstance(fact, FinancialFact)
    assert fact.period_start is None

def test_financial_fact_allows_same_period_start_and_end():
    fact = FinancialFact(
        company_id="123",
        cik="0000123456",
        concept="Revenue",
        value=Decimal("1000.00"),
        unit="USD",
        period_start=date(2023, 12, 31),
        period_end=date(2023, 12, 31),
        filed_at=date(2024, 1, 15),
        accession_number="0000123456-24-000001",
        frame=None,
        fiscal_year=2023,
        fiscal_period="Q4",
        form="10-K",
    )
    assert isinstance(fact, FinancialFact)
    assert fact.period_start == fact.period_end