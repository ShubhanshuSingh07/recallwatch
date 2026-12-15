from recallwatch.ingest.pipeline import run_ingestion
from unittest.mock import patch


def test_run_pipeline(tmp_path):
    fake_data = {
        "results":[
            {
            "recall_number": "A-1234",
            "recalling_firm": "Company A",
            "classification": "Class I",
            "reason_for_recall": "Safety",
            "report_date": "20261205",
            "state": "CA",
            },

            {
            "recalling_firm": "Company B",
            "classification": "Class II",
            "reason_for_recall": "Something",
            "report_date": "20261206",
            "state": "NY",
        }

        ]
    }

    #mocking to make sure this is a unit test
    with patch(
        "recallwatch.ingest.pipeline.fetch_recalls",
         return_value = fake_data, 
    ):
        records, filepath, quarantine_path = run_ingestion(limit = 5, data_dir = tmp_path)
        assert filepath.exists()
        assert filepath.suffix == ".json"
        assert quarantine_path.exists()
        assert len(records) == 1