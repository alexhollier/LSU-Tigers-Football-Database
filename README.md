# LSU Tigers Football Database

CSC 4402: Introduction to Database Management Systems, Fall 2026
Group: Tyler Gates, Maddie Nguyen, Alex Hollier, Andrew Underwood, Micah Broussard

This project includes a SQLite database created for the LSU football program. It has five test queries and a desktop popup app along with an optional command-line interface for listing, inserting, updating, and deleting records within the app.

## Files in the Zip

| File Name | Purpose of File |
| --- | --- |
| `LSU_Tigers_Football.db` | The populated SQLite database of 9 tables |
| `LSU_Tigers_Football_Data.xlsx` | Source data that includes a "Sources & Notes" sheet |
| `football_db_cli.py` | Application entry point, table definitions, and input checks |
| `football_db_app.py` | The desktop interface through a popup |
| `assets/lsu_football.png` | Logo for the desktop app |
| `test_queries.sql` | The 5 test queries |
| `test_football_queries.py` | The code to run the 5 test queries and give the results |
| `test_football_db_cli.py` | Automated tests for the application |
| `TESTING.md` | Test instructions and expected results |

All files should be in one folder.

## Requirements

- Python version 3.8 or newer (check with `python3 --version`).
- No extra packages are needed. Only the standard library is used (`sqlite3`, `tkinter`, `unittest`).

## Database

File: `LSU_Tigers_Football.db`

| Table | What data it stores |
| --- | --- |
| `Admin` | Administrators |
| `Coaches` | Coaches (with their paying administrator) |
| `Staff` | Support staff (with their paying administrator) |
| `Student Managers` | Student managers (with their supervising staff member) |
| `Student Workers` | Student workers (with their paying administrator) |
| `Players` | The roster including their NIL |
| `Coaches_Coach_Players` | Relationship of which coaches coach which players |
| `Staff_Advises_Players` | Relationship of which staff advise which players |
| `Managers_Help_Players` | Relationship of which student managers assist which players |

Foreign keys are defined between the tables. The app will turn them on for every connection. 
In DB Browser for SQLite, enable **Foreign Keys** in Preferences > Database.

The player, coach, staff, and administrator data comes from LSU's public roster and staff directory while the student managers, student workers, and all ID numbers are generated sample data. See the "Sources & Notes" sheet in `LSU_Tigers_Football_Data.xlsx`.

## Run the test queries

From the project folder:

```sh
python3 test_football_queries.py
```

The script will open the database read-only, run the 5 queries in `test_queries.sql`, print each result, and check each row. A successful run ends with `OK`. Expected results are in `TESTING.md`.

## Run the application

Launch the desktop app:

```sh
python3 football_db_cli.py
```

Run it from the project folder. The app opens `LSU_Tigers_Football.db` beside the script.
Keep `assets/lsu_football.png` beside the script so the LSU logo can load.

To use the terminal interface instead:

```sh
python3 football_db_cli.py --cli
```

The app has five interfaces:

1. **Program Administrator** - manages `Admin`
2. **Coaching Staff** - manages `Coaches`
3. **Player Services** - manages `Players`
4. **Athletic Department Staff** - manages `Staff`
5. **Student Managers** - manages `Student Managers`
5. **Student Support Staff** - manages `Student Managers` and `Student Workers`

In the desktop app, click an interface in the sidebar. Student Support Staff has two buttons at the top for switching between Student Managers and Student Workers. Then use **Add record**, **Edit selected**, **Delete selected**, and **Refresh**.

## Features

- Required text fields reject blank values.
- Employee and student ID fields reject non-numeric and non-positive IDs.
- `Phase` must be Offense, Defense, or Special Teams. `Year` for managers and workers must be New or Returning.
- `Paid_By_Admin_ID` and `Supervisor_ID` are optional. You can leave them blank for none or unknown.
- Invalid menu choices show a clear error instead of terminating.
- SQLite errors are translated into readable messages:
  - duplicate primary or unique keys
  - foreign key violations
  - missing records
  - general database constraints
- Primary keys cannot be changed by the update interface.

## Test the application

From the project folder, run:

```sh
python test_football_queries.py
```

The tests use a temporary empty copy of the database's real schema, so the real database is not modified. One test checks that the app's column lists match the database's columns. These tests need `tkinter`.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `unable to open database file` or `no such table` | Run from the project folder and ensure `LSU_Tigers_Football.db` is in it. |
| The desktop window does not open | Use `python3 football_db_cli.py --cli`. |
| `No module named 'tkinter'` | Install a Python with tkinter, or use `--cli`. |
| A test query fails after using the app | The app changed the data. Restore your copy of the original database. |
| `foreign key violation` | The ID does not exist. Use an existing ID or leave it blank. |