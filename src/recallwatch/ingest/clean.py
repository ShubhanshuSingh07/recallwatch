from datetime import datetime, date, timezone
from recallwatch.ingest.models import  RecallRecord
from pathlib import Path
import json
from pydantic import ValidationError

def parse_fda_date(raw_date : str) -> date:
    return datetime.strptime(raw_date, "%Y%m%d").date()



def clean_records(raw_records: list, quarantine_path : str) -> list:
    recall_records = []
    path = Path(quarantine_path)

    path.parent.mkdir(parents = True, exist_ok = True) #check if path exists


    for raw_record in raw_records:
        try:
            # directly accessing values without using get function because all fields are mandatory and we need to raise error if any absent
            recall_number = raw_record["recall_number"]
            recalling_firm = raw_record["recalling_firm"]
            classification = raw_record["classification"]
            reason_for_recall = raw_record["reason_for_recall"]
            raw_report_date = raw_record["report_date"]
            state = raw_record["state"]


            report_date = parse_fda_date(raw_report_date)
            record = RecallRecord(recall_number = recall_number,recalling_firm = recalling_firm,classification = classification,reason_for_recall = reason_for_recall,report_date = report_date,state = state)
            recall_records.append(record)
        except (KeyError, ValueError, ValidationError) as exc:
            record = {
                "raw_record": raw_record,
                "error": str(exc)
            }
            with path.open("a", encoding = "utf-8") as file: #opening quarantine path in append mode because it is a jsonl
                json.dump(record, file)
                file.write("\n")

    return recall_records