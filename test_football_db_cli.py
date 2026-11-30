import sqlite3
import tempfile
import unittest

from football_db_cli import DEFAULT_DATABASE, TABLES, FootballDatabaseCLI
from football_db_app import FootballDatabaseApp


def real_schema():
    """Return the CREATE statements from the real database so tests track it."""
    connection = sqlite3.connect(DEFAULT_DATABASE)
    try:
        rows = connection.execute(
            "SELECT sql FROM sqlite_master WHERE type = 'table' AND sql IS NOT NULL"
        ).fetchall()
    finally:
        connection.close()
    return ";\n".join(row[0] for row in rows) + ";"


SCHEMA = real_schema()


class ScriptedInput:
    def __init__(self, values):
        self.values = iter(values)

    def __call__(self, prompt=""):
        try:
            return next(self.values)
        except StopIteration:
            raise AssertionError(f"No scripted input remains at prompt: {prompt}")


class FootballDatabaseCLITests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.temp.close()
        connection = sqlite3.connect(self.temp.name)
        connection.executescript(SCHEMA)
        connection.close()
        self.output = []

    def run_cli(self, values):
        with FootballDatabaseCLI(
            self.temp.name,
            input_func=ScriptedInput(values),
            output_func=self.output.append,
        ) as cli:
            cli.run()
        return cli

    def tearDown(self):
        import os
        os.unlink(self.temp.name)

    def test_all_main_menu_options_and_back_menu_options(self):
        values = [
            "1", "1", "5",
            "2", "1", "5",
            "3", "1", "5",
            "4", "1", "5",
            "5", "1", "9",
            "6",
        ]
        self.run_cli(values)

        text = "\n".join(self.output)
        self.assertIn("Program Administrator Interface", text)
        self.assertIn("Coaching Staff Interface", text)
        self.assertIn("Player Services Interface", text)
        self.assertIn("Athletic Department Staff Interface", text)
        self.assertIn("Student Support Staff Interface", text)
        self.assertIn("Goodbye.", text)

    def test_crud_in_main_table_interfaces(self):
        values = [
            "2",
            "2",
            "Football", "Quarterbacks", "100000", "Test Coach", "9001", "5", "",
            "1",
            "3", "9001", "3", "200000",
            "1",
            "4", "9001",
            "1",
            "5",
            "6",
        ]
        self.run_cli(values)

        text = "\n".join(self.output)
        self.assertIn("Success: record inserted into Coaches.", text)
        self.assertIn("Success: Salary updated for Employee_ID 9001.", text)
        self.assertIn("Success: record Employee_ID = 9001 deleted.", text)

    def test_support_staff_interface_all_options(self):
        values = [
            "5",
            "1",
            "2", "Equipment", "13.5", "Manager One", "9101", "3", "New", "",
            "3", "9101", "2", "14",
            "4", "9101",
            "5",
            "6", "12", "Worker One", "Returning", "9201", "",
            "7", "9201", "1", "12.5",
            "8", "9201",
            "9",
            "6",
        ]
        self.run_cli(values)
        text = "\n".join(self.output)
        self.assertIn("record inserted into Student Managers", text)
        self.assertIn("Hourly Salary updated for Student_ID 9101", text)
        self.assertIn("record inserted into Student Workers", text)
        self.assertIn("Hourly Salary updated for Student_ID 9201", text)

    def test_bad_menu_choice_text_and_integer_input(self):
        values = [
            "bad",
            "1",
            "bad",
            "2",
            "2",
            "Football", "", "Coordinator", "Bad salary", "100000", "Bad Coach",
            "not-a-number", "8001", "5", "",
            "5",
            "6",
        ]
        self.run_cli(values)
        text = "\n".join(self.output)
        self.assertIn("choose a number", text)
        self.assertIn("whole number", text)

    def test_duplicate_key_and_missing_delete_errors(self):
        values = [
            "3",
            "2",
            "Midfield", "Offense", "First Player", "Freshman", "4", "No", "QB", "7", "9301", "1000",
            "2",
            "Offense", "Duplicate Player", "Freshman", "4", "No", "QB", "8", "9301", "1000",
            "4", "9999",
            "5",
            "6",
        ]
        self.run_cli(values)
        text = "\n".join(self.output)
        self.assertIn("duplicate primary/unique key", text)
        self.assertIn("no Players record", text)
        self.assertIn("Phase must be one of", text)

    def test_tables_match_database_columns(self):
        connection = sqlite3.connect(self.temp.name)
        try:
            for table, spec in TABLES.items():
                actual = [
                    row[1]
                    for row in connection.execute(
                        f'PRAGMA table_info("{table}")'
                    )
                ]
                expected = [name for name, _kind in spec["columns"]]
                self.assertEqual(actual, expected, table)
        finally:
            connection.close()

    def test_popup_app_insert_and_update_record(self):
        app = FootballDatabaseApp.__new__(FootballDatabaseApp)
        app.connection = sqlite3.connect(self.temp.name)
        try:
            app._save_record(
                "Coaches",
                {
                    "Department": "Football",
                    "Name": "Test Coach",
                    "Paid_By_Admin_ID": None,
                    "Employee_ID": 9001,
                    "Years of Employment": 5,
                    "Salary": 100000,
                    "Position": "Quarterbacks",
                },
                None,
            )
            app._save_record(
                "Coaches",
                {"Salary": 200000},
                {"Employee_ID": 9001},
            )
            row = app.connection.execute(
                'SELECT "Salary" FROM "Coaches" WHERE "Employee_ID" = 9001'
            ).fetchone()
            self.assertEqual(row, (200000,))
        finally:
            app.connection.close()


if __name__ == "__main__":
    unittest.main()
