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
