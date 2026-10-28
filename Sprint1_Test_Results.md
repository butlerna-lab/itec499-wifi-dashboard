# CP-4 Sprint 1 Automated Test Results

Project: Trinity Washington University Wi-Fi Satisfaction Dashboard  
Test date: October 27, 2026  
Environment: Windows, project `.venv` Python, built-in unittest, Playwright with installed Microsoft Edge (headless).

## Scope and execution

Reviewed `wifi sat.capstone`, `survey_dashboard.py`, the separate Streamlit
`app.py`, the original CSV headers and records, `requirements.txt`, `README.md`,
the generated `wifi_survey_dashboard.html`, and existing tests. The acceptance
suite uses the existing loader, cleaner, summary, HTML generator, and real CLI.
Expected values come from an independent `csv.DictReader` pass and arithmetic.
Browser checks inspect the actual rendered DOM, not just HTML placeholders.

The Windows Store `python` alias was inaccessible. The project's virtual
environment was placed first on PATH for the test process, then the requested
command was executed from the project directory:

```powershell
$env:PATH = (Join-Path (Get-Location) '.venv\Scripts') + ';' + $env:PATH
python -m unittest discover -s tests -v
```

## Acceptance results

Each row maps to the matching `test_acNN_...` method in `tests/test_dashboard.py`.

| ID | Test description | Expected result | Actual result | Status |
| --- | --- | --- | --- | --- |
| AC-01 | Load the original CSV using independent and application readers. | Both readers process 1,000 responses. | Both returned 1,000 records. | Pass |
| AC-02 | Check required survey headers and generate HTML without obsolete network fields. | All seven specified fields exist; ssid, signal_strength, and band are unnecessary. | Actual fields validated; obsolete fields absent from CSV and required field list; HTML embedded all 1,000 records. | Pass |
| AC-03 | Compare satisfaction summary with independent full-dataset calculation. | Same average using all valid responses. | Both calculations returned 3.212. | Pass |
| AC-04 | Independently calculate speed/reliability; test rating boundaries and labels. | Speed 3.234; reliability 3.229; valid scale 1–5, not measured Mbps. | Both means matched; 1 and 5 retained; 0 and 6 excluded; speed chart explicitly labels perceived ratings. | Pass |
| AC-05 | Check five buildings, record counts, and all three building-level means. | All five buildings processed with matching independent means. | Counts and every mean matched; AC-08 additionally verified rendered building bars. | Pass |
| AC-06 | Execute the generator to a temporary wifi_survey_dashboard.html and inspect its structure/data. | Successful exit; overview, seven charts, eight-column table, 1,000 embedded rows. | File generated; all expected chart/table containers and records present. AC-08 verified rendered content. | Pass |
| AC-07 | Exercise nonexistent input, missing headers, zero-byte file, header-only dataset, and invalid ratings. | Clear errors for absent/invalid schemas; empty data remains usable; invalid ratings excluded without dropping responses or substituting zero. | CLI errors returned exit 1 without traceback/output creation; header-only input generated empty HTML with exit 0; invalid-rating checks and browser empty states passed. | Pass |
| AC-08 | Use real Edge browser events for every building/device combination, plus reset and edge cases. | Filtered metrics, table IDs, seven charts, values, sample sizes, and bar widths agree with independently filtered CSV; full-data cards stay fixed. | All 24 combinations passed. Reset restored 1,000 rows; mobile layout had no page overflow; missing/invalid, no-match, and empty states worked; no JavaScript errors. | Pass |
| AC-09 | Compare source and embedded records/IDs and SHA-256 before/after generation. | No unexpected duplication/exclusion/reordering or source-file modification. | All 1,000 unique IDs and cleaned records preserved; SHA-256 unchanged. | Pass |
| AC-10 | Run the actual main script from project directory with default arguments. | Exit 0, 1,000-response success message, usable default HTML output. | Exit 0; default wifi_survey_dashboard.html created with all records. Real browser render tested under AC-08. | Pass |

## Independently verified data

| Building | Responses | Satisfaction | Speed rating | Reliability rating |
| --- | ---: | ---: | ---: | ---: |
| Paden | 211 | 2.928910 | 2.985782 | 2.933649 |
| Main | 229 | 3.611354 | 3.689956 | 3.576419 |
| Cuvilly | 222 | 2.671171 | 2.585586 | 2.711712 |
| Trinity Center | 189 | 3.835979 | 3.857143 | 3.825397 |
| Kerby | 149 | 3.013423 | 3.060403 | 3.127517 |
| Entire dataset | 1,000 | 3.212000 | 3.234000 | 3.229000 |

Original CSV SHA-256 (unchanged by generation):

```text
592a9f62c655f1e9722e1d3130c3c85fc316d8372fa62a0e329dde82cd1e2288
```

## Errors discovered and corrections

- Initial run: 24 tests executed; 23 passed and AC-08 reported one cleanup error:
  `Event loop is closed! Is Playwright already stopped?` The new test attempted
  to close the browser after Playwright had stopped. Corrected test-resource
  cleanup using ExitStack so the browser closes before the event loop stops.
  No assertions were removed or weakened.
- Environment issue: the Windows Store Python alias was inaccessible. Used the
  working project virtual environment; README explains activation and explicit
  interpreter commands. No system Python settings were changed.
- Existing Streamlit AppTest emitted its standard missing ScriptRunContext
  warning. Its render/filter assertions passed; this was not a test failure.
- No dashboard implementation defect was found in this run. No dashboard code,
  chart design, CSV, or existing functionality was changed for this task.

## Final testing summary

Final rerun, actual terminal output:

```text
Ran 24 tests in 16.045s

OK
```

**24 passed, 0 failed, 0 errors, 0 skipped.** This includes the 10 new acceptance
tests and all 14 existing tests. All AC-01 through AC-10 passed after execution.
Generated HTML remains a local artifact excluded from Git.

The standalone HTML dashboard uses Python's standard library. The complete
test suite also requires the existing project dependencies, and AC-08 requires
the test-only Playwright dependency plus installed Microsoft Edge. When
Playwright is missing, AC-08 is explicitly skipped and must not be reported as
passed. Browser launch errors fail the test. Only Edge was exercised in this run;
other browsers and live campus network performance are outside this evidence.
