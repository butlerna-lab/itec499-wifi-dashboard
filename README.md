# Trinity Washington University Wi-Fi Satisfaction Dashboard

## Standalone HTML dashboard (capstone demonstration)

The complete Python, HTML, CSS, and JavaScript implementation is in
`wifi sat.capstone`. `survey_dashboard.py` is a convenience entry point that loads
that same implementation. Edit `wifi sat.capstone` to change the HTML dashboard.

The original HTML generator now uses the actual survey fields instead of network
names, signal strength, bands, or measured Mbps. It preserves the blue-and-white
cards and horizontal bar charts and needs only Python's standard library.
The source CSV is not modified. `app.py` remains the separate Streamlit dashboard.

In VS Code, open this project folder and choose **Terminal → New Terminal**.
Run in PowerShell:

```powershell
python survey_dashboard.py
Start-Process .\wifi_survey_dashboard.html
```

If Python is available only through the project's virtual environment, replace
`python` with `.\.venv\Scripts\python.exe`. The original command also works:

```powershell
python "wifi sat.capstone"
```

The generator reads the root `wifi_survey_synthetic.csv` relative to the script,
so it also works when launched from another directory. To use a different file:

```powershell
python survey_dashboard.py --csv "path\survey.csv" --output "dashboard.html"
```

The output is a self-contained HTML file: open it in Edge, Chrome, or Firefox.
It needs JavaScript enabled, but no server, internet connection, database,
chart library, or Python process running after generation. Regenerate it after
changing the CSV. Generated HTML is a local artifact excluded from Git.

### Features and calculation rules

- Four full-dataset summary cards: response count, satisfaction, speed rating,
  and reliability rating. These remain unchanged when filters are applied.
- Separate selected-results cards, seven labeled charts, a lowest-satisfaction
  building summary, top complaint types, and a scrollable eight-column table.
- Building and device dropdowns apply together to every selected-results view;
  Reset filters restores all responses. Charts retain horizontal bars.
- The five buildings are Paden, Main, Cuvilly, Trinity Center, and Kerby.
- All CSV rows count as responses. Each average uses available numeric ratings
  from 1 through 5. Blank, nonnumeric, infinite, or out-of-range ratings become
  unavailable and are excluded from the relevant average, never set to zero.
- Empty category values appear as Unknown in charts. The literal issue type
  `None` means no complaint and is preserved. Top complaint percentages use all
  selected responses with a nonblank issue type, including `None` in the denominator.
- Rating bars share a 0–5 baseline for comparison; valid ratings are 1–5.
  Counts beside average bars show the number of valid ratings used.
- Missing headers produce a readable error. Header-only datasets, missing values,
  and filter combinations with no results display unavailable/empty states.
- The table displays every selected response, not a top-25 subset. CSV text is
  inserted safely as text. The dashboard identifies the data as synthetic.

### Verification

For the supplied CSV, the expected results are **1,000 responses**, satisfaction
**3.212**, speed **3.234**, and reliability **3.229** (cards round to two decimals).
Building counts: Paden 211, Main 229, Cuvilly 222, Trinity Center 189, Kerby 149.
The most common complaint is Dropped connection: 221 responses (22.1%).

Run the project tests using the existing virtual environment:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

The HTML generator uses only the standard library. Existing Streamlit tests need
the project's `requirements.txt` dependencies. Optional browser automation uses
Playwright and installed Microsoft Edge; it is not a dashboard dependency:

```powershell
.\.venv\Scripts\python.exe -m pip install playwright
.\.venv\Scripts\python.exe tests/browser_html_dashboard.py
```

Browser checks cover all 24 building/device combinations against the CSV,
averages, chart rendering, reset, narrow-screen overflow, missing/invalid data,
empty results, and JavaScript errors. Manually try Main + Laptop, compare the
selected count with the table, reset to 1,000, and resize the browser.

### Five-minute video outline

1. **0:00–0:45:** Introduce the capstone question and the synthetic 1,000-response
   dataset. Explain that ratings are perceptions, not measured network performance.
2. **0:45–1:30:** Show the CSV headers and run `python survey_dashboard.py` in
   VS Code. Open the HTML and explain the four full-dataset metrics.
3. **1:30–2:45:** Compare buildings across satisfaction, speed, and reliability;
   show issue counts/frequency, device satisfaction, and time-of-day satisfaction.
4. **2:45–3:45:** Select a building and a device. Show the selected-results cards,
   charts, summaries, and table updating together. Reset to all 1,000 responses.
5. **3:45–4:30:** Discuss the lowest-satisfaction buildings and common complaints.
   Describe where further investigation might help without claiming a proven cause.
6. **4:30–5:00:** Explain the simple flow: Python validates CSV → embeds JSON in
   HTML → JavaScript filters and calculates → CSS draws responsive cards/bars.
   Mention the passing tests and synthetic-data limitations.

## Separate Streamlit dashboard

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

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
survey_dashboard.py
wifi sat.capstone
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
