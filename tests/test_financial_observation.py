# import pytest
# from datetime import date

# from ai_intelligence_platform.domain import (
#     FinancialObservation,
#     FinancialObservationError,
# )
# from ai_intelligence_platform.ingestion.financial_observation import (
#     transform_financial_observation,
# )


# def test_transform_standalone_calendar_quarter():
#     raw_observation = {
#         "concept": "RevenueFromContractWithCustomerExcludingAssessedTax",
#         "unit": "USD",
#         "start": "2026-01-01",
#         "end": "2026-03-31",
#         "val": 11_164_000_000,
#         "filed": "2026-04-29",
#     }

#     result = transform_financial_observation(
#         company_id="abbott",
#         raw_observation=raw_observation,
#     )

#     assert isinstance(result, FinancialObservation)
#     assert result.company_id == "abbott"
#     assert result.concept == (
#         "RevenueFromContractWithCustomerExcludingAssessedTax"
#     )
#     assert result.value == 11_164_000_000
#     assert result.unit == "USD"
#     assert result.period_start == date(2026, 1, 1)
#     assert result.period_end == date(2026, 3, 31)
#     assert result.filed_at == date(2026, 4, 29)


# def test_ytd_returns_none():
#     raw_observation = {
#         "concept": "RevenueFromContractWithCustomerExcludingAssessedTax",
#         "unit": "USD",
#         "start": "2026-01-01",
#         "end": "2026-06-30",
#         "val": 21_500_000_000,
#         "filed": "2026-04-29",
#     }

#     result = transform_financial_observation(
#         company_id="abbott",
#         raw_observation=raw_observation,
#     )

#     assert result is None

# def test_transform_with_missing_filing_date():
#     raw_observation = {
#         "concept": "RevenueFromContractWithCustomerExcludingAssessedTax",
#         "unit": "USD",
#         "start": "2026-01-01",
#         "end": "2026-03-31",
#         "val": 11_164_000_000,
#         "filed": None,
#     }

#     with pytest.raises(FinancialObservationError):
#         transform_financial_observation(
#             company_id="abbott",
#             raw_observation=raw_observation,
#         )   