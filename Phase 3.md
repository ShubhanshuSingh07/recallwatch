

Fetch records, retain raw response, validate records with pydantic, normalzie dates and quarantine malformed records with their exact validation errors.


3A: fetching the records using httpx

3B: save exactly what we fetched

3C: convert into recallrecord

3D: Quarantine bad records


instead of requests we will use httpx.


create src/recallwatch/ingest/fetch.py


import httpx

  

FDA_ENFORCEMENT_URL = "https://api.fda.gov/food/enforcement.json"

  

def fetch_recalls(limit: int = 200) -> dict:

    response = httpx.get(FDA_ENFORCEMENT_URL, params = {"limit" : limit}, timeout = 10.0) -> fetching data from the API -> JSON

  

    response.raise_for_status() -> for reliability if 200 OK then everything continues else exception is raised

  

    return response.json() -> get the json python object from the response


now we need to test if this fetcher is working or not:

things we need to test -> is the returned response a python dict, does it contain our results and is the result length appropriate

from recallwatch.ingest.fetch import fetch_recalls

  

def test_fetch_recalls():

    data = fetch_recalls(limit = 5)

  

    assert isinstance(data, dict)

    assert "results" in data

    assert len(data["results"]) == 5



# Unit Test vs Integration Test


Code + external system -> Integration test

Unit Test -> test of small piece of code in isolation

Now we need to preserve the raw data -> to check upstream errors if they appear in the future

ingest/save.py


import json

from pathlib import Path

  

def save_raw(data : dict, filepath : str) -> None:

    path = Path(filepath) -> creates a path object standard way of python files working system

  

    path.parent.mkdir(parents = True, exist_ok = True) -> create the path directory if it doesn't exist

  

    with path.open("w", encoding="utf-8") as file:

        json.dump(data, file, indent = 2) -> opening the file and saving the raw data


then we have to test if the saved data and actual data are the same:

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


#tmp_path is a temporary path pytest creates for this particular test


Now to connect fetch and save we need to create a small pipeline orchestrator engine.
but we need to make sure every fetch is saved separate from one another to isolate possible upstream data quality issues

ingest/pipeline.py
from datetime import datetime, timezone

from pathlib import Path

  
  

from recallwatch.ingest.fetch import fetch_recalls

from recallwatch.ingest.save import save_raw

  

def run_ingestion(limit: int = 200) -> Path:

    data = fetch_recalls(limit = limit)

  

    timestamp = datatime.now(timzone.utc).strftime("%Y%m%dT%H%M%SZ")

  
  

    filepath = Path("data/raw")/f"recalls_{timestamp}".json

  

    save_raw(data, str(filepath))

  

    return filepath



Testing:

We do not need to test it with fetch_recalls again as we have already tested it once.

Now we introduce something called mocking. 
because the pipeline is just bothered with the orchestration not where the data came from so mocking workds

we need to keep it as a unit test only


from recallwatch.ingest.pipeline import run_ingestion

from unittest.mock import patch

  
  

def test_run_pipeline():

    fake_data = {

        "results":[

            {"recall_number" : "F-TEST-123"}

        ]

    }

  

    with patch(

        "recallwatch.ingest.pipeline.fetch_recalls",

         return_value = fake_data,

    ):

        filepath = run_ingestion(limit = 5) -> tells that whenever this block is running and whenever pipeline.py calls for fetch_recalls return fake data instead

    assert filepath.exists()

    assert filepath.suffix == ".json"



Now we need to update the pipeline.py so that is takes the data directory from the settings:

from datetime import datetime, timezone

from pathlib import Path

  
  

from recallwatch.ingest.fetch import fetch_recalls

from recallwatch.ingest.save import save_raw

from recallwatch.settings import Settings

  

def run_ingestion(limit: int = 200) -> Path:

    settings = Settings()

    data = fetch_recalls(limit = limit)

  

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

  
  

    filepath = Path(settings.data_dir)/"raw"/f"recalls_{timestamp}.json"

  

    save_raw(data, str(filepath))

  

    return filepath


also we need to make sure the test pipeline used tmp_path -> dependency injection

we allow the option to pass the data_dir to the user 

so final upgraded pipeline:

from datetime import datetime, timezone

from pathlib import Path

  
  

from recallwatch.ingest.fetch import fetch_recalls

from recallwatch.ingest.save import save_raw

from recallwatch.settings import Settings

  

def run_ingestion(limit: int = 200, data_dir: str | Path | None = None) -> Path:

    if data_dir:

        base_dir = Path(data_dir)

    else:

        settings = Settings()

        base_dir = Path(settings.data_dir)

    data = fetch_recalls(limit = limit)

  

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

  
  

    filepath = base_dir /"raw"/f"recalls_{timestamp}.json"

  

    save_raw(data, str(filepath))

  

    return filepath


final upgraded test:
from recallwatch.ingest.pipeline import run_ingestion

from unittest.mock import patch

  
  

def test_run_pipeline(tmp_path):

    fake_data = {

        "results":[

            {"recall_number" : "F-TEST-123"}

        ]

    }

  

    with patch(

        "recallwatch.ingest.pipeline.fetch_recalls",

         return_value = fake_data,

    ):

        filepath = run_ingestion(limit = 5, data_dir = tmp_path)

    assert filepath.exists()

    assert filepath.suffix == ".json"


Now We have to add retries to account for API fetch failures:

2 important failure catergories:

httpx.RequestError  -> communication issue -> retry
httpx.HTTPStatusError -> Server never responded -> retry for only appropriate status codes


first for network errors

3 attempts with 1 sec delay then give up

import httpx

import time

from recallwatch.settings import Settings

  

FDA_ENFORCEMENT_URL = "https://api.fda.gov/food/enforcement.json"

  

settings = Settings() -> retries, timeout, delay from settings

  

def fetch_recalls(limit: int = 200, retries: int = settings.fda_retries, retry_delay : float = settings.fda_retry_delay, timeout = settings.fda_timeout) -> dict:

    for attempt in range(retries):

        try:

            response = httpx.get(FDA_ENFORCEMENT_URL, params = {"limit" : limit}, timeout = timeout)

            response.raise_for_status()

  

            return response.json()

        except httpx.RequestError: -> if network error

            if attempt == retries - 1:

                raise

            time.sleep(retry_delay)

        except httpx.HTTPStatusError as exc:

            status_code = exc.response.status_code

  

            if status_code != 429 and status_code < 500: -> only errors where retry is needed gets checked

                raise

  

            if attempt == retries - 1:

                raise

  

            time.sleep(retry_delay)


test_fetch_retry:
import httpx

from unittest.mock import patch

  

from recallwatch.ingest.fetch import fetch_recalls

  
  

def test_fetch_retries_on_request_error():

    successful_response = httpx.Response(

                            200,

                            json={"results": []},

                            request=httpx.Request(

                            "GET",

                            "https://api.fda.gov/food/enforcement.json",                        ),

            )

    server_error_response = httpx.Response(

        503,

        request=httpx.Request(

            "GET",

            "https://api.fda.gov/food/enforcement.json"

        )

    )

    with patch(

        "recallwatch.ingest.fetch.httpx.get",

        side_effect = [

            server_error_response,

            server_error_response,

            successful_response,

  

        ],

    ) as mock_get:

  

        data = fetch_recalls(limit = 5, retries = 3, retry_delay = 0.0)

  

        assert data == {"results" : []}

        assert mock_get.call_count == 3




# Validation and Quanrantine:


first basic code to assuming no validation errors:

from datetime import datetime, date

from recallwatch.ingest.models import  RecallRecord

  

def parse_fda_date(raw_date : str) -> date:

    return datetime.strptime(raw_date, "%Y%m%d").date()

  
  
  

def clean_record(raw_record: dict) -> RecallRecord:

    recall_number = raw_record.get("recall_number", "")

    recalling_firm = raw_record.get("recalling_firm", "")

    classification = raw_record.get("classification", "")

    reason_for_recall = raw_record.get("reason_for_recall", "")

    raw_report_date = raw_record.get("report_date", "")

    state = raw_record.get("state", "")

  

    report_date = parse_fda_date(raw_report_date)

  

    return RecallRecord(recall_number = recall_number,recalling_firm = recalling_firm,classification = classification,reason_for_recall = reason_for_recall,report_date = report_date,state = state)



but now we need to make sure that the fields that are required i.e. all six fields in our case do not use .get function of the dictionary rather they are accessed raw_record["recall_number"] in this way

from datetime import datetime, date, timezone

from recallwatch.ingest.models import  RecallRecord

from pathlib import Path

import json

from pydantic import ValidationError

  

def parse_fda_date(raw_date : str) -> date:

    return datetime.strptime(raw_date, "%Y%m%d").date()

  
  
  

def clean_records(raw_records: list, quarantine_path : str) -> list:

    recall_records = []

    path = Path(quarantine_path)

  

    path.parent.mkdir(parents = True, exist_ok = True)

  
  

    for raw_record in raw_records:

        try:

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

            with path.open("a", encoding = "utf-8") as file:

                json.dump(record, file)

                file.write("\n")

  

    return recall_records


