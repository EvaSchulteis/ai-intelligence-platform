from dataclasses import dataclass
from datetime import date
from decimal import Decimal

@dataclass 
class FinancialObservation:
    company_id: str
    concept: str
    value: Decimal
    unit: str
    period_start: date
    period_end: date
    filed_at: date
