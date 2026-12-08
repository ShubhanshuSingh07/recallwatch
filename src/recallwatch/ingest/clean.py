from datetime import datetime, date

def parse_fda_date(raw_date : str) -> date:
    return datetime.strptime(raw_date, "%Y%m%d").date()