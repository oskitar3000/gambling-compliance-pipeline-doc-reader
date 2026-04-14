from pydantic import BaseModel
from typing import List, Optional, Any, Dict


class KYCData(BaseModel):
    name: Optional[str] = None
    date_of_birth: Optional[str] = None
    nationality: Optional[str] = None
    document_number: Optional[str] = None
    address: Optional[str] = None
    expiry_date: Optional[str] = None


class SourceOfFundsData(BaseModel):
    name: Optional[str] = None
    income_type: Optional[str] = None
    amount: Optional[str] = None
    employer: Optional[str] = None
    bank: Optional[str] = None


class RiskReportData(BaseModel):
    player_id: Optional[str] = None
    risk_level: Optional[str] = None
    flags: Optional[List[str]] = None
    recommended_action: Optional[str] = None


class AffiliateContractData(BaseModel):
    parties: Optional[List[str]] = None
    start_date: Optional[str] = None
    value: Optional[str] = None
    commission_rate: Optional[str] = None
    key_clauses: Optional[List[str]] = None


class SuspiciousActivityReportData(BaseModel):
    subject: Optional[str] = None
    date: Optional[str] = None
    activity_type: Optional[str] = None
    amount: Optional[str] = None
    description: Optional[str] = None


class ExportRequest(BaseModel):
    data: Dict[str, Any]
    doc_type: str


DOCUMENT_SCHEMAS = {
    "kyc": {
        "name": "Know Your Customer (KYC)",
        "fields": {
            "name": "Full legal name of the individual",
            "date_of_birth": "Date of birth in YYYY-MM-DD format",
            "nationality": "Nationality or citizenship",
            "document_number": "ID/passport document number",
            "address": "Full residential address",
            "expiry_date": "Document expiry date in YYYY-MM-DD format",
        },
    },
    "source_of_funds": {
        "name": "Source of Funds",
        "fields": {
            "name": "Full name of the individual",
            "income_type": "Type of income (e.g. employment, self-employment, investments)",
            "amount": "Income amount with currency symbol",
            "employer": "Employer or business name",
            "bank": "Bank or financial institution name",
        },
    },
    "risk_report": {
        "name": "Risk Assessment Report",
        "fields": {
            "player_id": "Player or customer unique identifier",
            "risk_level": "Risk level (Low, Medium, High, or Critical)",
            "flags": "List of risk flags or concerns identified",
            "recommended_action": "Recommended compliance action",
        },
    },
    "affiliate_contract": {
        "name": "Affiliate Contract",
        "fields": {
            "parties": "List of parties named in the contract",
            "start_date": "Contract start date in YYYY-MM-DD format",
            "value": "Contract value or total compensation",
            "commission_rate": "Commission rate or percentage",
            "key_clauses": "List of key contract clauses or terms",
        },
    },
    "sar": {
        "name": "Suspicious Activity Report (SAR)",
        "fields": {
            "subject": "Subject of the report — individual or entity name",
            "date": "Date of suspicious activity in YYYY-MM-DD format",
            "activity_type": "Type of suspicious activity",
            "amount": "Financial amount involved with currency",
            "description": "Detailed description of the suspicious activity",
        },
    },
}
