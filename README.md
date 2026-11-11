# Trinity Washington University Wi-Fi Satisfaction Dashboard

An ITEC 499 capstone dashboard for exploring student-reported Wi-Fi satisfaction,
speed, reliability, and connection issues using **synthetic survey data**.
The running dashboard is [`app.py`](app.py), built with Streamlit and Plotly.

## Run the dashboard

From PowerShell in the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

If `.venv` already exists, skip the first command. Open the local URL printed by
Streamlit in your browser. Using the explicit interpreter avoids PowerShell
activation restrictions and the Windows Store `python` alias.

The application reads `data/wifi_survey_synthetic.csv` relative to the project
folder. SQL Server configuration is optional and is not needed to run the
CSV dashboard. Keep the tracked `assets/` folder with the application.

## Dashboard features

- Filter survey results by location, device type, and time period.
- Compare satisfaction, speed, and reliability ratings across campus locations.
- Explore device satisfaction, connection issue types and frequency, and
  regression analysis of survey ratings.
- Review student comments by location.
- View a purple arcade-style interface with interactive Plotly charts.

The supplied dataset contains 1,000 generated responses across Paden, Main,
Cuvilly, Trinity Center, and Kerby. Ratings describe perceptions on a 1-5 scale;
they are not measured throughput or signal strength. Missing observations remain
missing. The runtime loader validates required columns, response IDs, rating
values, and survey categories. An explicit cleaning workflow is available in
[`utils/clean_survey.py`](utils/clean_survey.py).

## Legacy standalone HTML dashboard

[`wifi sat.capstone`](wifi%20sat.capstone) is retained as a legacy implementation.
[`survey_dashboard.py`](survey_dashboard.py) loads that implementation as a
convenience entry point. To generate and open its standalone HTML output:

```powershell
python survey_dashboard.py
Start-Process .\wifi_survey_dashboard.html
```

This generator uses Python's standard library and reads the root
`wifi_survey_synthetic.csv`. To supply another CSV or output filename:

```powershell
python survey_dashboard.py --csv "path\survey.csv" --output "dashboard.html"
```

The HTML version includes full-dataset metrics, building/device filters, seven
horizontal charts, selected-results summaries, and a response table. Its overall
cards remain unchanged by filters. Regenerate the HTML after changing the CSV.
The generated file works without a running Python process and is excluded from Git.

## Verification

Install runtime and test dependencies, then run the suite:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-test.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Tests cover analysis, data cleaning, Streamlit rendering/chart identity, and the
legacy HTML dashboard. Browser acceptance checks use Playwright with installed
Microsoft Edge. If Playwright is unavailable, AC-08 is skipped; Edge launch
failures fail the test. Check the actual output before claiming browser coverage.

The recorded October 27, 2026 Sprint 1 run passed 24 tests without skips; this is
historical evidence, not a claim about a new run. See
[Sprint 1 test results](Sprint1_Test_Results.md) and the
[progress log](Sprint1_Progress_Log.md).

## Optional SQL Server connection check

Copy `.env.example` to `.env` and configure `MSSQL_SERVER` and `MSSQL_DATABASE`
for your existing SQL Server instance. Authentication options are documented in
[`.env.example`](.env.example). Keep `.env` private.

```powershell
.\.venv\Scripts\python.exe test_connection.py
```

This runs read-only `SELECT 1`; it does not create a database or import survey
data. The check exits with code 0 on success and 1 on failure. A live connection
requires a configured SQL Server instance and the appropriate ODBC driver.

## Project layout

| Path | Purpose |
| --- | --- |
| `app.py` | Running Streamlit dashboard |
| `assets/` | Dashboard styling and visual effects |
| `data/` | Survey datasets used by the Streamlit dashboard |
| `utils/` | Loading, validation, cleaning, analysis, and database helpers |
| `analysis/survey_analysis.py` | Descriptive analysis and report generation |
| `database/schema.sql` | SQL schema |
| `reports/` | Analysis output and data quality documentation |
| `tests/` | Automated checks and browser verification |
| `wifi sat.capstone`, `survey_dashboard.py` | Legacy HTML dashboard implementation and launcher |
| `CHANGELOG.md` | Dated change history and verification records |

## Scope and limitations

This project analyzes generated survey responses; it does not perform network
scans, packet capture, real-time monitoring, or establish actual campus network
conditions. Statistical relationships do not establish causation. Findings can
illustrate areas for further investigation, but cannot prove that a network
change will improve service. Do not collect identifying information or perform
unauthorized monitoring.

See [CHANGELOG.md](CHANGELOG.md) for version history. Local secrets, virtual
environments, caches, and generated dashboard HTML must stay out of commits.
