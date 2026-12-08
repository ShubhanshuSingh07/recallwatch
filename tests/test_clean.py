from datetime import date
from recallwatch.ingest.clean import parse_fda_date


def test_parse_fda_date():
    result = parse_fda_date("20261205")
    assert result == date(2026, 12, 5)