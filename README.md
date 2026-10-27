# Campus Wi-Fi Reliability Analytics Dashboard

ITEC 499 capstone setup for Trinity Washington University. The starter dashboard
uses the supplied survey CSV to summarize student-reported speed, reliability,
satisfaction, and device type. It does not perform network scans, packet
capture, real-time monitoring, or machine learning.

The project charter describes Tableau as the planned visualization tool. This
setup uses Streamlit instead, as requested, while keeping the charter's survey
analytics scope, privacy principles, SQL Server storage, and limitations.

## Project contents

```text
app.py
requirements.txt
data/
  wifi_survey_synthetic.csv
database/
  schema.sql
pages/
  README.md
reports/
  README.md
utils/
  data_loader.py
  database.py
```

## Test a SQL Server connection

Copy `.env.example` to `.env` and set `MSSQL_SERVER` and `MSSQL_DATABASE`
to your existing SQL Server instance and database. For a named SQL Express
instance, the server may be `localhost\SQLEXPRESS`. The default uses Windows
authentication; SQL authentication settings are described in `.env.example`.
Keep `.env` private; Git ignores it.

Run from PowerShell in the project folder:

```powershell
.\.venv\Scripts\python.exe test_connection.py
```

The test opens a connection, executes the read-only query `SELECT 1`, and closes
the connection. It returns exit code 0 on success or 1 on failure. It does not
create a database or load survey data. Connection attempts use a five-second
login timeout. Failure output hides driver details to avoid exposing credentials.

## Project scope and responsible use

- Treat results as voluntary, self-reported student feedback, not measured
  network performance.
- Document validation decisions, survey limitations, and the response count
  before presenting conclusions.
- Do not collect identifying data or perform unauthorized scans, monitoring,
  or packet-level analysis.
- Recommendations should be supported by the survey findings and framed as
  areas for further investigation, not proof that a network change will work.
- This setup is a runnable starter, not the complete capstone analysis,
  final recommendations, or final project report.
