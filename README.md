# LSU Tigers Football Database Interfaces

This project provides five command-line interfaces for the LSU Tigers Football SQLite database:

1. **Program Administrator** - manages `Admin`
2. **Coaching Staff** - manages `Coaches`
3. **Player Services** - manages `Players`
4. **Athletic Department Staff** - manages `Staff`
5. **Student Support Staff** - manages `Student Managers` and `Student Workers`

Together, the interfaces support listing, inserting, updating, and deleting records.

## Run

```powershell
python football_db_cli.py
```

Run it from the repository directory. The application opens `LSU Tigers Football.db` beside this file.

## Features

- Required text fields reject blank values.
- Employee and student ID fields reject non-numeric and non-positive IDs.
- Invalid menu choices show a clear error instead of terminating.
- SQLite errors are translated into readable messages:
  - duplicate primary or unique keys
  - foreign key violations
  - missing records
  - general database constraints
- Primary keys cannot be changed by the update interface.

## Test

```powershell
python -m unittest -v test_football_db_cli.py
```

The tests use a temporary copy of the six-table schema, so the real database is not modified.

## Interface screenshots

Generated interface screenshots are stored in the `screenshots` folder:

- [Program Administrator](screenshots/01_program_administrator.png)
- [Coaching Staff](screenshots/02_coaching_staff.png)
- [Player Services](screenshots/03_player_services.png)
- [Athletic Department Staff](screenshots/04_athletic_department_staff.png)
- [Student Support Staff](screenshots/05_student_support_staff.png)

Create or refresh the screenshots with:

```powershell
python generate_screenshots.py
```
