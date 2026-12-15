from recallwatch.storage.sqlite import init_db, insert_records
import sqlite3

def test_init_db(tmp_path):
    database_path = tmp_path / "database.db"
    init_db(database_path)

    with sqlite3.connect(database_path) as con:
        cur = con.cursor()

        cur.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
          AND name = ?
    """, ("recalls",))

        exists = cur.fetchone() is not None
    
    assert exists



def test_insert_records(tmp_path):
    records = [{
            "recall_number": "A-1234",
            "recalling_firm": "Company A",
            "classification": "Class I",
            "reason_for_recall": "Safety",
            "report_date": "20261205",
            "state": "CA",
            },

            {
            "recall_number": "A-1235",
            "recalling_firm": "Company B",
            "classification": "Class II",
            "reason_for_recall": "Something",
            "report_date": "20261206",
            "state": "NY",
        }]
    database_path = tmp_path / "database.db"
    init_db(database_path)
    insert_records(database_path, records)
    with sqlite3.connect(database_path) as con:
        cur = con.cursor()
        cur.execute("SELECT * FROM recalls")
        rows = cur.fetchall()
        assert len(rows) == 2
    