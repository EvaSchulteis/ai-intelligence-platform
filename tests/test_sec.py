# import pytest
# from decimal import Decimal
# from datetime import date

# from ai_intelligence_platform.domain import FinancialFact
# from ai_intelligence_platform.ingestion.sec import sec

# def fake_financial_fact(*args):
#     return FinancialFact(
#         company_id="123",
#         cik="0000123456",
#         concept="Revenue",
#         value=Decimal("1000.00"),
#         unit="USD",
#         period_start=date(2023, 1, 1),
#         period_end=date(2023, 12, 31),
#         filed_at=date(2024, 1, 15),
#         accession_number="0000123456-24-000001",
#         frame=None,
#         fiscal_year=2023,
#         fiscal_period="Q4",
#         form="10-K"
#     )

# def test_financial_fact_creation(monkeypatch):
#     monkeypatch.setattr(
#         sec,
#         "get_source_response",
#         fake_financial_fact
#     )

#     observation = sec.fetch_financial_fact(company="123")

#     assert isinstance(observation, FinancialFact)
#     assert observation.company_id == "123"
#     assert observation.cik == "0000123456"
#     assert observation.concept == "Revenue"
#     assert observation.value == Decimal("1000.00")
#     assert observation.unit == "USD"
#     assert observation.period_start == date(2023, 1, 1)
#     assert observation.period_end == date(2023, 12, 31)
#     assert observation.period_start < observation.period_end
#     assert observation.filed_at == date(2024, 1, 15)
#     assert observation.accession_number == "0000123456-24-000001"
#     assert observation.frame is None
#     assert observation.fiscal_year == 2023
#     assert observation.fiscal_period == "Q4"
#     assert observation.form == "10-K"
    