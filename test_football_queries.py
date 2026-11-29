import sqlite3
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATABASE = ROOT / "LSU_Tigers_Football.db"

# Expected rows for the populated database submitted with the project.
EXPECTED = [
    [("Admin", 9), ("Coaches", 17), ("Players", 112), ("Staff", 57),
     ("Student Managers", 22), ("Student Workers", 10)],
    [("Sam Leavitt", "QB", 4100000), ("Jordan Seaton", "OT", 4100000),
     ("Whit Weeks", "LB", 1850000)],
    [("Defense", 22), ("Offense", 29), ("Special Teams", 4)],
    [("Admin", 4140000), ("Coaches", 26900000), ("Staff", 5769000)],
    [("Manager", "New", 12.33), ("Manager", "Returning", 13.10),
     ("Worker", "New", 11.00), ("Worker", "Returning", 12.00)],
]


class FootballQueries(unittest.TestCase):
    def test_populated_database(self):
        db = sqlite3.connect(DATABASE.as_uri() + "?mode=ro", uri=True)
        self.addCleanup(db.close)
        queries = (ROOT / "test_queries.sql").read_text().strip().split(";")
        self.assertEqual(queries.pop(), "", "End each query with a semicolon")
        self.assertEqual(len(queries), len(EXPECTED))
        for number, (query, expected) in enumerate(zip(queries, EXPECTED), 1):
            with self.subTest(query=number):
                cursor = db.execute(query)
                rows = cursor.fetchall()
                print(query.strip().splitlines()[0][3:])
                print(" | ".join(column[0] for column in cursor.description))
                for row in rows:
                    print(" | ".join(map(str, row)))
                print()
                self.assertEqual(rows, expected)


if __name__ == "__main__":
    unittest.main()
