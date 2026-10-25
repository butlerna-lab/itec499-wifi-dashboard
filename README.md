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

The CSV in `data/` is a copy of the supplied dataset. No replacement or
additional survey data is generated. Comments are excluded from the dashboard
preview by default. Do not add names, email addresses, or other identifying
information to the dataset.

## Requirements

- Python 3.10 or newer
- Microsoft SQL Server (optional for running the local CSV dashboard)
- Microsoft ODBC Driver 18 for SQL Server (needed for SQL Server connections)

## Create and activate a virtual environment

Run these commands from this project folder in PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, enable it for the current terminal only and
activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

To use Command Prompt instead:

```bat
py -3 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run the dashboard

With the virtual environment active:

```powershell
streamlit run app.py
```

The dashboard reads `data/wifi_survey_synthetic.csv` relative to `app.py`.
Keep the supplied file at that path or update `DATA_PATH` in `app.py` if you
intentionally move it.

## SQL Server setup

1. Install Microsoft ODBC Driver 18 for SQL Server separately from Python
   packages.
2. Create a SQL Server database for the project, for example
   `CampusWifiAnalytics`.
3. Open `database/schema.sql` in SQL Server Management Studio while connected
   to that database and execute it.
4. Copy `.env.example` to `.env` and set the connection values for your local
   SQL Server. The `.env` file is ignored by Git.

The project includes a SQLAlchemy/PyODBC connection helper in
`utils/database.py`. The starter dashboard reads its CSV locally; it does not
connect to or write to SQL Server yet.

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

## Version history

See [CHANGELOG.md](CHANGELOG.md) for the retrospective development history and
future changes. The current dashboard is `app.py`; `wifi sat.capstone` is a
legacy signal-data script that does not support the supplied survey schema.
Git snapshots begin with the repository's initial commit; earlier changes are
documented rather than represented as fabricated historical commits.

## Clean and audit survey data

From the project folder, run:

```powershell
.\.venv\Scripts\python.exe -m utils.clean_survey wifi_survey_synthetic.csv
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

If your source is named `wifi_survey_synthetic(1).csv`, pass that exact quoted
path instead. This workspace contained only the version without `(1)`.
Outputs are `data/wifi_survey_cleaned.csv` and
`reports/data_quality_report.json`; a readable summary is in
`reports/data_quality_report.md`. Use `--output` and `--report` with new paths
for another run: existing outputs and the original source are never overwritten.
Missing ratings are never imputed. See the report for validation vocabulary,
exclusion rules, missing-field counts, and source hashes.
