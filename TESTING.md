# Football database test queries

From the project folder, run:

```sh
python test_football_queries.py
```

On Windows, `py test_football_queries.py` also works. The runner uses Python 3 and its built-in SQLite module. Keep the Python file, `test_queries.sql`, and `LSU_Tigers_Football.db` together when submitting the zip. The file with underscores contains the generated data. The runner opens it read-only, prints the five result sets, and checks every row. A successful run ends with an OK status. A failure identifies the query number.

To run the SQL by hand, open `LSU_Tigers_Football.db` in DB Browser for SQLite, choose **Execute SQL**, and run each numbered statement from `test_queries.sql`.

## Sample results

| Query | Expected output for the submitted data |
| --- | --- |
| 1. Roster counts | Admin 9, Coaches 17, Players 112, Staff 57, Student Managers 22, Student Workers 10 |
| 2. Top three NIL amounts | Sam Leavitt (QB) $4,100,000, Jordan Seaton (OT) $4,100,000, Whit Weeks (LB) $1,850,000. Student ID breaks ties. |
| 3. Redshirts by phase | Defense 22, Offense 29, Special Teams 4 |
| 4. Salary totals | Admin $4,140,000, Coaches $26,900,000, Staff $5,769,000 |
| 5. Average hourly wages | New managers $12.33, returning managers $13.10, new workers $11.00, returning workers $12.00 |
