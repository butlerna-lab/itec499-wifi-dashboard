# CP-4 Sprint 1 Progress Log

## October 27, 2026 - Automated acceptance testing

- Reviewed the existing Python/HTML dashboard, CSV headers, generated HTML,
  dependencies, README, and earlier tests. Used existing functions and retained
  the dashboard design and original dataset.
- Added `tests/test_dashboard.py` with ten unittest acceptance tests covering
  AC-01 through AC-10, including real Edge browser testing for JavaScript filters.
  Checked every one of the 24 building/device combinations against independently
  read CSV data, including displayed metrics, charts, and table records.
- Initial execution found a browser-test cleanup error. Fixed the resource
  cleanup order without weakening assertions. Used the project virtual
  environment because the Windows Store Python alias was inaccessible.
- Final full-suite run: **24 passed, 0 failed, 0 errors, 0 skipped**. The application
  generated its default HTML successfully from all 1,000 responses. Overall means
  were satisfaction 3.212, speed 3.234, and reliability 3.229. CSV integrity checks
  passed; no application code changes were required.
- Added test dependency instructions and testing/presentation guidance to README.
  Detailed evidence and remaining environment requirements are recorded in
  `Sprint1_Test_Results.md`. The project uses Python, HTML, CSS, and JavaScript.
