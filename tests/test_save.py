from recallwatch.ingest.save import save_raw
import json


def test_save_raw(tmp_path):
    data = {
        "results": [
            {"recall_number" : "F-TEST-123"}
        ]
    }

    filepath = tmp_path / "recalls.json"

    save_raw(data, str(filepath))

    assert filepath.exists()

    with filepath.open("r", encoding = "utf-8") as file:
        saved_data = json.load(file)
    
    assert saved_data == data