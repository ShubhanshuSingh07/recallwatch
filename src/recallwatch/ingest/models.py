from datetime import date
from pydantic import BaseModel


class RecallRecord(BaseModel):
    recall_number: str
    recalling_firm: str
    classification: str
    reason_for_recall: str
    report_date: date
    state: str
