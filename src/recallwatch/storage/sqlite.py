import sqlite3
from pathlib import Path

def init_db(database_path: str) -> None:

    db_path = Path(database_path)
    db_path.parent.mkdir(parents = True, exist_ok = True)

    
    with sqlite3.connect(database_path) as con:

        cur = con.cursor()

        cur.execute('''CREATE TABLE IF NOT EXISTS recalls (
                        recall_number TEXT PRIMARY KEY,
                        recalling_firm TEXT,
                        classification TEXT,
                        reason_for_recall TEXT,
                        report_date TEXT,
                        state TEXT);''')
        con.commit()
    

def insert_records(database_path: str, records: list) -> None:

    with sqlite3.connect(database_path) as con:
        cur = con.cursor()

        for record in records:
            recall_number = record["recall_number"]
            recalling_firm = record["recalling_firm"]
            classification = record["classification"]
            reason_for_recall = record["reason_for_recall"]
            report_date = record["report_date"]
            state = record["state"]
            try:
                cur.execute("INSERT INTO recalls VALUES (?, ?, ?, ?, ?, ?);",  (recall_number, recalling_firm, classification, reason_for_recall, report_date, state))
            except sqlite3.IntegrityError:
                pass

            con.commit()
    