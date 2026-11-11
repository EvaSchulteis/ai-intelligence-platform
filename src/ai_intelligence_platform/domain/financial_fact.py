from dataclasses import dataclass
from datetime import date
from decimal import Decimal

@dataclass
class FinancialFact:
    """A class representing a financial fact observed for a company.
    Attributes:
        company_id (str): The unique identifier of the company.
        cik (str): The Central Index Key (CIK) of the company.
        concept (str): The financial concept being observed.
        value (Decimal): The observed value of the financial fact.
        unit (str): The unit of measurement for the observed value.
        period_start (date | None): The start date of the reporting period.
        period_end (date): The end date of the reporting period.
        filed_at (date): The date when the observation was filed.
        accession_number (str): The accession number of the filing.
        frame (str | None): The frame of the observation.
        fiscal_year (int | None): The fiscal year of the observation.
        fiscal_period (str | None): The fiscal period of the observation.
        form (str): The form type of the filing."""
    company_id: str
    cik: str
    concept: str
    value: Decimal
    unit: str
    period_start: date | None
    period_end: date
    filed_at: date
    accession_number: str
    frame: str | None
    fiscal_year: int | None
    fiscal_period: str | None
    form: str

    def __post_init__(self):
        if self.company_id is None or self.company_id.strip() == "":
            raise ValueError("company_id cannot be None or empty")
        if self.concept is None or self.concept.strip() == "":
            raise ValueError("concept cannot be None or empty")
        if self.period_start is not None:
            if self.period_start > self.period_end:
                raise ValueError("period_start cannot be after period_end")
