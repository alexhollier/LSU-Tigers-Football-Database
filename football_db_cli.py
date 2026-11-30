import sqlite3
from pathlib import Path


DEFAULT_DATABASE = Path(__file__).with_name("LSU_Tigers_Football.db")


TABLES = {
    "Admin": {
        "key": "Employee_ID",
        "columns": [
            ("Department", "text"),
            ("Name", "text"),
            ("Employee_ID", "employee_id"),
            ("Years of Work", "integer"),
            ("Salary", "integer"),
            ("Job Title", "text"),
        ],
    },
    "Coaches": {
        "key": "Employee_ID",
        "columns": [
            ("Department", "text"),
            ("Name", "text"),
            ("Employee_ID", "employee_id"),
            ("Years of Employment", "integer"),
            ("Salary", "integer"),
            ("Position", "text"),
        ],
    },
    "Players": {
        "key": "Student_ID",
        "columns": [
            ("Phase", "text"),
            ("Name", "text"),
            ("Year", "integer"),
            ("Eligibility", "integer"),
            ("Redshirt", "text"),
            ("Position", "text"),
            ("Number", "integer"),
            ("Student_ID", "student_id"),
            ("NIL", "integer"),
        ],
    },
    "Staff": {
        "key": "Employee_ID",
        "columns": [
            ("Department", "text"),
            ("Name", "text"),
            ("Employee_ID", "employee_id"),
            ("Years of Employment", "integer"),
            ("Job Title", "text"),
            ("Salary", "integer"),
        ],
    },
    "Student Managers": {
        "key": "Student_ID",
        "columns": [
            ("Department", "text"),
            ("Salary", "integer"),
            ("Name", "text"),
            ("Student_ID", "student_id"),
            ("Year", "integer"),
            ("Job Title", "text"),
        ],
    },
    "Student Workers": {
        "key": "Student_ID",
        "columns": [
            ("Salary", "integer"),
            ("Name", "text"),
            ("Student_ID", "student_id"),
            ("Job Title", "text"),
        ],
    },
}


def quote_identifier(identifier):
    return '"' + identifier.replace('"', '""') + '"'


class FootballDatabaseCLI:
    def __init__(self, database=DEFAULT_DATABASE, input_func=input, output_func=print):
        self.database = str(database)
        self.input = input_func
        self.output = output_func
        self.connection = sqlite3.connect(self.database)
        self.connection.execute("PRAGMA foreign_keys = ON")

    def close(self):
        self.connection.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()

    def prompt(self, label):
        return self.input(f"{label}: ").strip()

    def prompt_required_text(self, label):
        while True:
            value = self.prompt(label)
            if value:
                return value
            self.output("Error: text input cannot be blank.")

    def prompt_integer(self, label, minimum=0, maximum=None):
        while True:
            value = self.prompt(label)
            try:
                number = int(value)
                if number < minimum:
                    raise ValueError
                if maximum is not None and number > maximum:
                    raise ValueError
                return number
            except ValueError:
                if maximum is None:
                    self.output(f"Error: enter a whole number at least {minimum}.")
                else:
                    self.output(
                        f"Error: enter a whole number from {minimum} through {maximum}."
                    )

    def prompt_field(self, name, kind):
        if kind == "text":
            return self.prompt_required_text(name)
        if kind == "employee_id":
            return self.prompt_integer(name, minimum=1)
        if kind == "student_id":
            return self.prompt_integer(name, minimum=1)
        if kind == "integer":
            return self.prompt_integer(name)
        raise ValueError(f"Unknown field kind: {kind}")

    def execute(self, sql, parameters=()):
        try:
            cursor = self.connection.execute(sql, parameters)
            self.connection.commit()
            return cursor
        except sqlite3.IntegrityError as error:
            self.connection.rollback()
            message = str(error).lower()
            if "foreign key" in message:
                self.output(
                    "Error: foreign key violation. The referenced record does not exist "
                    "or is required by another record."
                )
            elif "unique" in message or "primary key" in message:
                self.output(
                    "Error: duplicate primary/unique key. That record ID already exists "
                    "or is in use."
                )
            else:
                self.output(f"Error: data constraint violation: {error}")
            return None
        except sqlite3.Error as error:
            self.connection.rollback()
            self.output(f"Database error: {error}")
            return None

    def list_rows(self, table):
        cursor = self.execute(
            f'SELECT * FROM {quote_identifier(table)} '
            f'ORDER BY {quote_identifier(TABLES[table]["key"])}'
        )
        if cursor is None:
            return
        rows = cursor.fetchall()
        if not rows:
            self.output(f"\n{table}: no records found.")
            return
        names = [description[0] for description in cursor.description]
        self.output(f"\n{table} ({len(rows)} record(s))")
        self.output(" | ".join(names))
        self.output("-" * max(40, sum(len(name) for name in names) + 3 * len(names)))
        for row in rows:
            self.output(" | ".join("" if value is None else str(value) for value in row))

    def insert_row(self, table):
        values = {}
        for name, kind in TABLES[table]["columns"]:
            values[name] = self.prompt_field(name, kind)
        names = list(values)
        placeholders = ", ".join("?" for _ in names)
        sql = (
            f'INSERT INTO {quote_identifier(table)} '
            f'({", ".join(quote_identifier(name) for name in names)}) '
            f'VALUES ({placeholders})'
        )
        cursor = self.execute(sql, tuple(values[name] for name in names))
        if cursor is not None:
            self.output(f"Success: record inserted into {table}.")

    def update_row(self, table):
        key = TABLES[table]["key"]
        key_kind = next(kind for name, kind in TABLES[table]["columns"] if name == key)
        key_value = self.prompt_field(key, key_kind)
        exists = self.execute(
            f'SELECT 1 FROM {quote_identifier(table)} '
            f'WHERE {quote_identifier(key)} = ?',
            (key_value,),
        )
        if exists is None:
            return
        if exists.fetchone() is None:
            self.output(f"Error: no {table} record has {key} = {key_value}.")
            return

        for index, (name, kind) in enumerate(TABLES[table]["columns"], start=1):
            if name != key:
                self.output(f"{index}. {name}")
        choice = self.prompt("Field number to update")
        try:
            index = int(choice)
            selected = TABLES[table]["columns"][index - 1]
        except (ValueError, IndexError):
            self.output("Error: invalid field number.")
            return
        name, kind = selected
        if name == key:
            self.output("Error: the primary key cannot be updated in this interface.")
            return
        value = self.prompt_field(name, kind)
        cursor = self.execute(
            f'UPDATE {quote_identifier(table)} '
            f'SET {quote_identifier(name)} = ? '
            f'WHERE {quote_identifier(key)} = ?',
            (value, key_value),
        )
        if cursor is not None:
            self.output(f"Success: {name} updated for {key} {key_value}.")

    def delete_row(self, table):
        key = TABLES[table]["key"]
        key_kind = next(kind for name, kind in TABLES[table]["columns"] if name == key)
        key_value = self.prompt_field(key, key_kind)
        cursor = self.execute(
            f'DELETE FROM {quote_identifier(table)} '
            f'WHERE {quote_identifier(key)} = ?',
            (key_value,),
        )
        if cursor is not None:
            if cursor.rowcount == 0:
                self.output(f"Error: no {table} record has {key} = {key_value}.")
            else:
                self.output(f"Success: record {key} = {key_value} deleted.")

    def table_menu(self, table, title):
        while True:
            self.output(f"\n=== {title} Interface ===")
            self.output("1. List records")
            self.output("2. Insert record")
            self.output("3. Update record")
            self.output("4. Delete record")
            self.output("5. Back")
            choice = self.prompt("Choose an option")
            if choice == "1":
                self.list_rows(table)
            elif choice == "2":
                self.insert_row(table)
            elif choice == "3":
                self.update_row(table)
            elif choice == "4":
                self.delete_row(table)
            elif choice == "5":
                return
            else:
                self.output("Error: choose a number from 1 through 5.")

    def support_staff_menu(self):
        while True:
            self.output("\n=== Student Support Staff Interface ===")
            self.output("1. List student managers")
            self.output("2. Insert student manager")
            self.output("3. Update student manager")
            self.output("4. Delete student manager")
            self.output("5. List student workers")
            self.output("6. Insert student worker")
            self.output("7. Update student worker")
            self.output("8. Delete student worker")
            self.output("9. Back")
            choice = self.prompt("Choose an option")
            if choice == "1":
                self.list_rows("Student Managers")
            elif choice == "2":
                self.insert_row("Student Managers")
            elif choice == "3":
                self.update_row("Student Managers")
            elif choice == "4":
                self.delete_row("Student Managers")
            elif choice == "5":
                self.list_rows("Student Workers")
            elif choice == "6":
                self.insert_row("Student Workers")
            elif choice == "7":
                self.update_row("Student Workers")
            elif choice == "8":
                self.delete_row("Student Workers")
            elif choice == "9":
                return
            else:
                self.output("Error: choose a number from 1 through 9.")

    def run(self):
        while True:
            self.output("\n=== LSU Tigers Football Database ===")
            self.output("1. Program Administrator")
            self.output("2. Coaching Staff")
            self.output("3. Player Services")
            self.output("4. Athletic Department Staff")
            self.output("5. Student Support Staff")
            self.output("6. Exit")
            choice = self.prompt("Choose an interface")
            if choice == "1":
                self.table_menu("Admin", "Program Administrator")
            elif choice == "2":
                self.table_menu("Coaches", "Coaching Staff")
            elif choice == "3":
                self.table_menu("Players", "Player Services")
            elif choice == "4":
                self.table_menu("Staff", "Athletic Department Staff")
            elif choice == "5":
                self.support_staff_menu()
            elif choice == "6":
                self.output("Goodbye.")
                return
            else:
                self.output("Error: choose a number from 1 through 6.")


if __name__ == "__main__":
    import sys

    if "--cli" in sys.argv[1:]:
        with FootballDatabaseCLI() as cli:
            cli.run()
    else:
        from football_db_app import main

        main()
