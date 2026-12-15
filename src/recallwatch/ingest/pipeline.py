from datetime import datetime, timezone
from pathlib import Path


from recallwatch.ingest.fetch import fetch_recalls
from recallwatch.ingest.save import save_raw
from recallwatch.settings import Settings
from recallwatch.ingest.clean import clean_records

def run_ingestion(limit: int = 200, data_dir: str | Path | None = None) -> list:
    if data_dir: #path injection for testing 
        base_dir = Path(data_dir)
    else:
        settings = Settings()
        base_dir = Path(settings.data_dir)
    data = fetch_recalls(limit = limit)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    filepath = base_dir /"raw"/f"recalls_{timestamp}.json"
    quarantine_path = base_dir /"quarantine"/f"quarantine_records_{timestamp}.jsonl"   
    save_raw(data, str(filepath))
    records = clean_records(data["results"], quarantine_path)

    return records, filepath, quarantine_path