

for SQLite, we dont have a native DATE datatype to we will use TEXT data type in ISO format -> we can sort them lexicographically


first we create storage/sqlite.py where we initialize the database and test if the created database exists or not:

sqlite.py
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



test_sqlite.py:

from recallwatch.storage.sqlite import init_db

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



for insertion, we pass the connection into the function rather than the database_path to allow the caller to perform further actions if needed -> this is good for larger complex systems.

For our case we will use database_path only










