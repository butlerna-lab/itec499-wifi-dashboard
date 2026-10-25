# Survey data quality report

Source: `wifi_survey_synthetic.csv`. The requested `wifi_survey_synthetic(1).csv`
was not present in the workspace; the available supplied CSV was inspected.
The exact source path and SHA-256 hashes are in `data_quality_report.json`.

- Inspected: 1,000 records and 11 columns; expected shape confirmed.
- Retained: 1,000 records. Excluded: 0.
- Duplicate response IDs: 0. Exact duplicate rows: 0.
- Invalid ratings: 0. Ratings are whole numbers in 1-5.
- Unknown categories: 0.
- Text inconsistencies requiring normalization: 0.
- Missing comments: 250; retained as optional blanks.
- Other missing fields: 0. No ratings were imputed.
- Original source preserved; hash checked before and after processing.

## Missing values

| Column | Before | After |
| --- | ---: | ---: |
| response_id | 0 | 0 |
| location | 0 | 0 |
| device_type | 0 | 0 |
| speed_rating | 0 | 0 |
| reliability_rating | 0 | 0 |
| satisfaction_rating | 0 | 0 |
| issue_frequency | 0 | 0 |
| issue_type | 0 | 0 |
| time_period | 0 | 0 |
| student_year | 0 | 0 |
| comments | 250 | 250 |

## Rules and limitations

Category validation uses the explicit provisional vocabulary in
`utils/clean_survey.py`, derived from the starter data. No independent survey
codebook was available; confirm that vocabulary before processing new surveys.
Literal `None` in issue_type means no issue and is not treated as missing.

The module trims surrounding text whitespace and canonicalizes category case
and internal whitespace. It preserves comment content except outer whitespace.
Invalid or fractional ratings and unknown categories become blank, with their
original values and CSV record numbers recorded in the JSON audit. Missing
ratings stay blank. Such rows are retained for available-field analysis.
Rows with invalid/missing IDs and all rows sharing an ID are excluded, with
reasons recorded; the module does not choose between conflicting responses.
No such exclusions or replacements were needed for this file.

The dashboard still reads its original input. This cleaning task creates a
separate cleaned artifact without silently switching the dashboard's source.
