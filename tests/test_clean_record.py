from datetime import date
from recallwatch.ingest.clean import clean_records
import pytest

# for a single record

# def test_clean_record():
#     raw = {
#         "recall_number": "A-1234-2026",
#         "recalling_firm": "Company A",
#         "classification": "Class I",
#         "reason_for_recall": "Safety",
#         "report_date": "20261205",
#         "state": "CA",
#     }

#     result = clean_record(raw)

#     assert result.recall_number == "A-1234-2026"
#     assert result.recalling_firm == "Company A"
#     assert result.classification == "Class I"
#     assert result.reason_for_recall == "Safety"
#     assert result.report_date == date(2026, 12, 5)
#     assert result.state == "CA"

# def test_clean_record_missing_recall_number():
#     raw = {
#         "recalling_firm": "Company A",
#         "classification": "Class I",
#         "reason_for_recall": "Safety",
#         "report_date": "20261205",
#         "state": "CA",
#     }
#     with pytest.raises(KeyError):
#         result = clean_record(raw)

#         assert result.recall_number == "A-1234-2026"
#         assert result.recalling_firm == "Company A"
#         assert result.classification == "Class I"
#         assert result.reason_for_recall == "Safety"
#         assert result.report_date == date(2026, 12, 5)
#         assert result.state == "CA"


#for list of records


def test_clean_records_success(tmp_path):
    sample_recall_records = [
        {
            "recall_number": "A-1234",
            "recalling_firm": "Company A",
            "classification": "Class I",
            "reason_for_recall": "Safety",
            "report_date": "20261205",
            "state": "CA",
        },
        {
            "recall_number": "B-5678-2026",
            "recalling_firm": "Company B",
            "classification": "Class II",
            "reason_for_recall": 55,
            "report_date": "20261206",
            "state": "NY",
        },

        {
            "recall_number": "A-1234",
            "recalling_firm": "Company A",
            "classification": "Class I",
            "reason_for_recall": "Safety",
            "report_date": "NOT_A_DATE",
            "state": "CA",
        }

    ]
    quarantine_path = tmp_path / "quarantine_records.jsonl"
    recall_records = clean_records(sample_recall_records, quarantine_path)

    assert len(recall_records) == 1






    
