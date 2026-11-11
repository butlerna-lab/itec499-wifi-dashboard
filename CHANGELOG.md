# Dashboard change history

## November 11, 2026 - Refresh GitHub README

- Requested behavior: update the README on GitHub.
- Made the running Streamlit `app.py` dashboard the primary entry point, added
  installation/run commands, and documented current features, data paths,
  project structure, optional SQL Server setup, and synthetic-data limitations.
- Retained legacy HTML generation instructions and clarified that Sprint 1 test
  results are historical evidence. No application code changed in this update.
- Verification: checked commands, paths, and feature descriptions against source;
  checked local README links and ran `git diff --check`. Application tests were
  not rerun because this change only updates documentation.

## October 27, 2026 - CP-4 Sprint 1 acceptance evidence

- Requested behavior: add and run unittest acceptance tests for AC-01 through
  AC-10, browser-verify filters, document results and Sprint 1 progress.
- Added `tests/test_dashboard.py` with ten numbered acceptance tests using the
  existing functions and CLI. Real Edge checks compare every filtered metric,
  table ID, and all seven charts against independently read CSV calculations for
  all 24 filter combinations. Added test-only Playwright requirements.
- Initial run had a test-cleanup error (browser closed after Playwright stopped);
  corrected cleanup order without changing assertions or application behavior.
  The inaccessible Windows Store alias was bypassed with the existing `.venv`.
- Final verification: `python -m unittest discover -s tests -v` ran 24 tests in
  16.045 seconds: all passed, no failures/errors/skips. Default HTML generated
  successfully; 1,000 records and source CSV hash preserved. No application code
  or design changes were needed; existing user edits were left untouched.
- Added `Sprint1_Test_Results.md`, `Sprint1_Progress_Log.md`, and README testing
  commands and 8â€“10 minute presentation guidance.

## October 27, 2026 - Full code in original file

- Requested behavior: show the complete dashboard code in `wifi sat.capstone`.
- Moved the Python generator and embedded HTML/CSS/JavaScript into that file.
  `survey_dashboard.py` loads the same implementation as a convenience command;
  removed the separate template to keep one source of truth. Updated README.
- Verification: both commands processed 1,000 responses with unchanged averages;
  all 14 tests and Edge browser checks for all 24 filter combinations passed.

## October 27, 2026 - Compatible standalone HTML capstone dashboard

- Requested behavior: explicitly update the original HTML generator to use the
  actual survey CSV, retain its blue-and-white design, add seven survey charts,
  correct full-dataset metrics, table, filters, summaries, and run instructions.
- Inspected all 11 CSV headers and confirmed 1,000 responses across the five
  specified buildings. Replaced nonexistent network/signal/band requirements and
  the original top-25 calculations with survey fields and valid-rating averages.
- `wifi sat.capstone` now calls the readable standard-library generator in
  `survey_dashboard.py`; `assets/survey_dashboard.html` contains the responsive
  template and plain JavaScript. Both entry points generate the same offline HTML.
- Added building/device filters, reset, selected-result cards, seven horizontal
  charts, lowest-satisfaction buildings, complaint counts/shares, and the full
  eight-column table. Overall cards continue to use the entire dataset.
- Invalid ratings are excluded from averages without dropping responses; unknown
  categories and empty selections are handled. Embedded JSON and DOM text prevent
  CSV content from being interpreted as HTML. Original CSV files and the separate
  Streamlit `app.py` are unchanged.
- Verification: both generator commands ran successfully; all 14 unit/AppTest
  tests passed. Edge browser checks passed for all 24 building/device combinations,
  independently checked selected counts/averages, reset, seven charts, mobile
  layout, missing/invalid data, no-match and empty datasets, with no JS errors.
  Full-data means: satisfaction 3.212, speed 3.234, reliability 3.229.
- Updated README with VS Code commands, calculation rules, test commands, and a
  timed five-minute demonstration outline. Generated HTML stays excluded from Git.

## October 27, 2026 - Horizontal connection issue bars

- Requested behavior: make the Connection issues bar chart horizontal.
- Swapped the chart axes, set horizontal orientation, and moved the 0â€“100%
  range to the horizontal axis. Locations label the rows; issue types remain
  stacked with their existing colors.
- Verification: all 10 tests passed, including dashboard rendering, reruns,
  filtered chart rendering, and chart identity checks; reviewed the focused diff.

## October 27, 2026 - Remove rating relationships

- Requested behavior: remove the rating relationship section from the dashboard.
- Removed the Rating relationships tab, heatmap, sample-size table, and related
  captions/import from `app.py`. Updated chart-count expectations to eight.
- Verification: all 10 tests passed, including Streamlit rendering, reruns,
  filtered chart rendering, and unique chart keys. Legacy script unchanged.

## October 27, 2026 - SQL Server connection test

- Requested behavior: create a test SQL Server database connection.
- Added `test_connection.py` to run read-only `SELECT 1`, report success or
  configuration/connection failure, return a meaningful exit code, and dispose
  the engine without exposing driver errors or credentials.
- Resolve `.env` from the project directory and use a five-second login timeout.
  Documented configuration and execution in README.md.
- Verification: mocked success, missing configuration, and connection failure
  checks passed, including cleanup and sensitive-error suppression. Running the
  actual script reports missing configuration because no `.env` exists. Read-only
  probes of the three running local SQL Express instances failed with ODBC
  SSL/security-package errors; a live database connection remains unverified.

## Current baseline - October 25, 2026

This project began before Git was initialized. The entries below are a
retrospective record from the development conversation, in request order.
They are not historical Git commits or independently restorable snapshots.
The initial Git commit preserves the complete current implementation.

### Changes before version tracking

1. Opened the existing Campus Wi-Fi Reliability Analytics Streamlit dashboard
   in `app.py`, using the provided survey CSV. Installed project dependencies
   in `.venv`. The separate `wifi sat.capstone` script expects signal/network
   columns missing from the survey dataset and is retained as a legacy artifact.
2. Diversified charts: retained grouped speed/reliability bars, replaced the
   satisfaction histogram with a box plot by location, replaced device bars
   with a donut chart, and added a location/time satisfaction heatmap.
3. Applied a soft-to-deep purple and yellow chart palette.
4. Replaced chart colors with the exact requested palette: `#e5d9f2`,
   `#f5efff`, `#cdc1ff`, `#a594f9`, and `#7371fc`.
5. Removed the heatmap's time-period and campus-location axis titles while
   retaining category tick labels.
6. Moved location, device, and time filters from the sidebar to a three-column
   row above the summary metrics. Confirmed filtering still works.
7. Added matching lavender/periwinkle backgrounds and accents to metric cards.
8. Styled the full dashboard with a gradient background, hero header, filter
   panel, chart cards, data preview, consistent chart styling, and responsive
   spacing. Updated Streamlit sizing calls to `width="stretch"`.
9. Added yellow accents to the hero, badge, selected filter tags, focus styles,
   and selected metric borders.
10. Styled chart legends, axes, annotations, tooltips, trace outlines, and
    heatmap spacing for readability.
11. Added lavender graph borders and dark purple chart backgrounds; changed
    legends, axes, and donut labels to white. Kept heatmap cell values dark
    against their light fills.
12. Applied DotGothic16 headings and Space Mono text/chart fonts using Google
    Fonts. Loading those fonts requires browser internet access.
13. Added larger graph headings in dark panels with yellow borders.
14. Reverted step 13 at the user's request, restoring ordinary graph
    subheadings while keeping the other styling.

### Version tracking setup

- Prepared local Git tracking and this retrospective changelog.
- Excluded virtual environments, secrets, caches, logs, and generated HTML.
- Added contributor instructions to document and commit future dashboard
  changes, including user-requested reversals.
- Connected remote: `https://github.com/butlerna-lab/itec499-wifi-dashboard.git`.
- Prepared the initial commit on `main` with project-local Git author identity
  `butlerna-lab <butlerna-lab@users.noreply.github.com>`.
- Verification: Streamlit AppTest rendered all four charts and four metrics;
  combined location/device/time filters rendered without exceptions.
- Reviewed staged files and ignore rules; secrets, virtual environments, and
  local caches remain excluded.

## Future changes

Add a dated entry here for each dashboard change, recording what changed and
how it was verified. Git commits provide the actual restorable snapshots from
repository creation onward.

## October 25, 2026 - Reproducible survey cleaning

- Added a Pandas cleaning CLI with schema/shape checks, missingness reporting,
  duplicate-ID exclusions, whole-number rating validation, explicit category
  validation, and auditable text normalization. No missing ratings imputed.
- Preserved the original; produced a cleaned CSV, JSON audit, and readable report.
  The requested `(1)` filename was absent, so the available supplied CSV was used
  and identified by its exact path and hash.
- Inspected 1,000 rows and 11 columns; retained all rows, excluded none. Found
  250 optional blank comments, no other missing fields, and no invalid ratings,
  duplicate IDs, unknown categories, or text inconsistencies.
- Verified cleaning policies and overwrite protection with two unittest cases;
  completed the full-data cleaning run and confirmed source preservation.

## October 25, 2026 - Speed and reliability chart description

- Added a brief caption below the chart heading explaining the location
  comparison, student-reported averages, and interpretation of the 1-5 scale.
- Verification: Python syntax checked; chart data and calculations unchanged.

## October 25, 2026 - Device response share description

- Added a caption below the device-share heading explaining that slices show
  percentages of survey responses and reflect the selected filters.
- Verification: Python syntax checked; chart calculations unchanged.

## October 25, 2026 - Filtered student comments

- Added scrollable comment lists grouped by campus location below the charts.
  Lists follow location, device, and time filters; blank comments are omitted.
  Kept repeated submitted comments and rendered comment content as plain text.
- Added comment counts and empty-selection messages; source CSV unchanged.
- Verification: Streamlit AppTest matched displayed comment lists to source
  rows with no filters, a location filter, and combined location/device/time filters.

## October 25, 2026 - Deep purple dashboard backdrop

- Set dashboard and top header backgrounds to the requested `#211741`.
- Kept pale content panels and made the footer text light for contrast.
- Verification: Python syntax checked.

## October 25, 2026 - White text throughout the dashboard

- Applied white headings, captions, metric values, controls, comments, footer,
  and chart labels. Added a dark Streamlit theme for native widgets and tables.
- Darkened pale panels, metric cards, badges, and heatmap cells so white text
  remains readable; retained lavender chart fills and yellow border accents.
- Verification: Streamlit AppTest rendered all four charts without exceptions.

## October 25, 2026 - Unified comment location filter

- Replaced separate location comment panels with one dropdown and one scrollable
  list. Includes all currently selected locations or a single location.
- Main location/device/time filters still constrain comments; each comment
  identifies its location and blanks remain omitted.
- Verification: Streamlit AppTest checked all 750 nonblank comments, single
  location selection, and changing the main location filter without errors.

## October 25, 2026 - Plain comment text

- Removed numbering and location prefixes from each displayed comment.
- Kept the location dropdown and main dashboard filters unchanged.
- Verification: Python syntax checked; comments still render as plain text.

## October 25, 2026 - Yellow section borders

- Applied yellow borders to section panels, hero, graphs, metric cards,
  comments/preview expanders, and the data preview frame.
- Verification: Python syntax checked.

## October 25, 2026 - Remove graph grid lines

- Disabled horizontal/vertical axis grid lines and zero lines across graphs.
- Preserved axis labels, tick labels, and graph borders.
- Verification: Python syntax checked; shared chart styling covers both axes.

## October 25, 2026 - Highlight largest device share

- Highlighted the highest device response percentage in contrasting yellow;
  other slices use the lavender palette. The highlight follows active filters
  and includes all tied leaders.
- Explicitly bound pie colors to device categories to apply the color map.
- Verification: Streamlit AppTest confirmed the leading yellow slice and
  successful rendering after a device filter selection.

## October 25, 2026 - Contrasting satisfaction heatmap purples

- Expanded the satisfaction heatmap scale from deep purple for low ratings to
  light lavender for high ratings, preserving the fixed 1-5 rating scale.
- Explained the color direction in the caption and added a dark shadow to
  white cell labels for readability against lighter fills.
- Verification: Streamlit AppTest rendered all four charts without exceptions.

## October 25, 2026 - Retro game dashboard redesign

- Added a dedicated arcade stylesheet: purple starfield backdrop, pixel mascot,
  stepped-looking hard borders and shadows, HUD metric cards, arcade controls,
  screen frames, and comment cards. Kept white text and yellow/lavender accents.
- Preserved every existing title, subtitle, caption, dataset, chart calculation,
  chart color, and filter behavior. No new game scores or simulated data.
- Included mobile styling and visible keyboard focus without animation.
- Verification: compared Python ASTs to confirm the only application-code
  addition loads CSS; Streamlit AppTest rendered four charts, four metrics,
  all 750 comments, and combined filters without exceptions.

## October 25, 2026 - Subtle animated arcade background

- Added low-opacity purple pixel robots facing off with yellow beam accents
  and gently flying purple stars behind dashboard panels.
- Decorations ignore pointer input, use no external assets, and stop animating
  for reduced-motion preferences. Lowered their visibility on small screens.
- Preserved data, titles, subtitles, chart logic, and filter behavior.
- Verification: dashboard render check passed with all four charts.

## October 25, 2026 - Remove filters heading

- Removed the Filters heading above the top dropdowns; controls unchanged.
- Verification: Python syntax checked.

## October 25, 2026 - Condensed location comment summaries

- Replaced full comment lists with the most frequent exact comment for each
  location under current filters, including all ties and frequency/percentage.
- Uses original submitted text; excludes blank comments without inventing an
  average sentiment. Location dropdown and main dashboard filters retained.
- Verification: Streamlit AppTest compared displayed modes against Pandas
  counts for all locations and one selected location, including tied results.

## October 25, 2026 - Show only the selected comment location

- Removed the all-locations option from the comments dropdown and restricted
  comment summaries to its selected campus location.
- Preserved existing comment cards, frequency summaries, ties, and main filters.
- Verification: Streamlit AppTest selected every location and confirmed that
  only that location's summary appeared, without rendering errors.

## October 25, 2026 - Simplify comment counts

- Removed "nonblank" from comment count and frequency labels.
- Blank comments remain excluded; calculations unchanged. Syntax verified.

## October 25, 2026 - Stronger satisfaction contrast and top time labels

- Changed the satisfaction heatmap to near-black purple for low ratings and
  pale lavender for high ratings, keeping the fixed 1-5 rating scale and data.
- Moved time-of-day category labels to the top; axis titles remain hidden.
- Verification: Streamlit AppTest rendered the dashboard and confirmed the
  heatmap axis placement and color-scale endpoints.

## October 25, 2026 - Whole-number satisfaction legend

- Set the average satisfaction color legend ticks to 1, 2, 3, 4, and 5.
- Kept underlying averages and heatmap cell precision unchanged.
- Verification: Python syntax checked.

## October 25, 2026 - Heatmap palette and interactive device wheel

- Replaced the yellow leading device fill with the heatmap purple palette:
  larger shares use lighter purple, smaller shares deeper purple, ties match.
- Added yellow outlines around the donut slices, including inner/outer edges.
- Added explicit hover tooltips with device, response count, and percentage.
- Verification: Streamlit AppTest checked palette endpoints, yellow borders,
  tooltip configuration, and successful rendering with a device filter.

## October 25, 2026 - Thinner device wheel outline

- Reduced the yellow donut slice outline from 3 pixels to 0.5 pixels.
- Verification: Python syntax checked; chart values and interactions unchanged.

## October 25, 2026 - Remove device wheel outline

- Removed the donut slice border; retained purple fills and hover details.
- Verification: Python syntax checked.

## October 25, 2026 - Semi-transparent dropdown backgrounds

- Set dropdown field backgrounds to 50% opacity using an RGBA background;
  text, controls, and borders retain their full opacity.
- Verification: checked the dropdown CSS rule and alpha value.

## October 25, 2026 - Simplified chart hover text

- Removed field-name prefixes and extra trace-title boxes from graph tooltips.
- Tooltips retain referenced locations, times, devices, and numeric values.
- Verification: Streamlit AppTest rendered all charts and checked their hover
  templates for suppressed extra titles and removed response prefixes.

## October 25, 2026 - Arcade hover label styling

- Styled graph tooltips with deep purple backgrounds, yellow outlines, larger
  white Space Mono text, and bold referenced categories.
- Preserved simplified tooltip wording, values, and chart calculations.
- Verification: Streamlit AppTest checked tooltip borders and bold category
  formatting across all four charts without errors.

## October 25, 2026 - Smaller hover label font

- Reduced tooltip font size from 15 to 13 pixels, preserving existing styling.
- Verification: Python syntax checked.

## October 25, 2026 - Exact device slice colors

- Set Tablet to `#330A52`, Phone to `#B665F4`, and Laptop to `#EFDAFE`.
- Colors stay assigned to device types as filters change.
- Verification: Python syntax checked.

## October 25, 2026 - Yellow reliability bars

- Changed average reliability bars to yellow (`#f2cf66`).
- Verification: Python syntax checked; values and speed bars unchanged.

## October 25, 2026 - Softer reliability bars and simpler location axis

- Softened average reliability bars to pale yellow (`#F6DE95`).
- Removed the Campus location axis title beneath the grouped bar chart;
  retained location tick labels and all chart data.
- Verification: Python syntax checked.

## October 25, 2026 - Comment location bubbles

- Wrapped location headings in small purple pill badges with yellow outlines,
  white retro text, and spacing to separate them from comment summaries.
- Escaped location text for safe HTML rendering; filters and data unchanged.
- Verification: Streamlit AppTest rendered the location bubble without errors.

## October 25, 2026 - Disable graph hover labels

- Disabled hover labels across every graph through shared chart rendering.
- Preserved chart data, visible labels, legends, and filtering.
- Verification: Streamlit AppTest checked all four charts and each trace for
  disabled hover behavior.

## October 25, 2026 - Concise bar chart description

- Replaced the speed/reliability caption with a brief explanation of the
  average student ratings represented by the bars and their 1-5 scale.
- Verification: Python syntax checked; chart data unchanged.

## October 25, 2026 - Three most common comments

- Show up to three distinct comments for the selected location, ranked by
  frequency with alphabetical tie-breaking. Each has its own count/percentage.
- Preserved filters, location bubbles, plain comment text, and missing handling.
- Verification: Streamlit AppTest matched the displayed top three against
  source-data counts for every location.

## October 25, 2026 - Pale yellow comments backdrop

- Added a pale yellow background scoped to the comments section, with dark
  purple captions/comment text for contrast and existing purple location badges.
- Verification: Streamlit AppTest rendered the three comment summaries without
  exceptions. Chart styling and data unchanged.

## October 25, 2026 - Translucent yellow comments backdrop

- Set comments backgrounds to yellow at 20% opacity; restored white text for
  contrast against the resulting dark background and kept text fully opaque.
- Removed opaque individual comment fills. Verified CSS alpha value.

## October 25, 2026 - Yellow comment margins only

- Restored the comments section's original purple backdrop and controls.
- Confined translucent yellow to a narrow margin around each comment, keeping
  purple comment fills and white text.
- Verification: checked that section-wide yellow background rules were removed.

## October 25, 2026 - Restore original comment styling

- Removed yellow comment-margin accents and restored the original purple
  comment cards. Existing location badges and general section borders retained.
- Verification: confirmed the yellow comment-margin CSS override was removed.

## October 25, 2026 - Restore interactive graph hovering

- Re-enabled hover details on all graphs using the existing styled tooltips.
- Preserved chart values, filters, labels, and colors.
- Verification: Streamlit AppTest rendered all four charts and checked that
  hover mode and each trace's tooltip template are enabled.

## October 25, 2026 - Revert interactive hovering

- Reversed the last hover update, disabling hover labels on all graphs again.
- Verification: Python syntax checked; restored the previous shared hover settings.

## October 25, 2026 - White chart glow on hover

- Added a soft white frame glow when hovering over any chart.
- Kept data hover labels disabled; respected reduced-motion preferences.
- Verification: checked the shared chart hover selector and CSS declarations.

## October 25, 2026 - Mouse-following pixel star trail

- Added small, translucent purple/yellow stars that follow mouse movement,
  fade after 600 ms, and ignore pointer input. Limited particle count/rate.
- Disabled the effect for reduced-motion preferences and touch pointers;
  cleans up previous listeners on reruns to avoid duplicate trails.
- Required Streamlit 1.66+ for supported inline JavaScript rendering.
- Verification: Streamlit AppTest rendered all four charts without exceptions.
  Mouse animation requires browser interaction; it was not visually automated.

## October 25, 2026 - Bar chart legend above graph

- Moved the speed/reliability measure legend above the grouped bar chart in
  a horizontal row with space reserved above the plotting area.
- Verification: Streamlit AppTest confirmed the legend placement/orientation.

## October 25, 2026 - Remove measure legend title

- Removed the Measure title from the bar chart legend, retaining both entries.
- Verification: Python syntax checked.

## October 25, 2026 - Hero-style comments heading

- Styled the existing comments heading as a compact hero banner using the
  main hero's purple gradient, yellow border, pixel accent, and retro type.
- Preserved heading wording, summaries, data, and location selection.
- Verification: Streamlit AppTest rendered the new banner without exceptions.

## October 25, 2026 - Shorten comments description

- Removed the final sentence from the comments description.
- Verification: Python syntax checked; comment calculations unchanged.

## October 25, 2026 - Explain comment percentages

- Replaced the filters/blank-comments sentence with an explanation that each
  percentage represents its frequency among comments for the selected location
  and filters. Calculations unchanged.
- Verification: Python syntax checked.

## October 25, 2026 - Playful comment location badges

- Restyled location names as rounded purple speech bubbles with lavender
  outlines, small yellow pixel stars, and speech tails.
- Preserved location text, data, filters, and comment summaries.
- Verification: checked scoped badge styles and decorative pseudo-elements.

## October 25, 2026 - Correct synthetic data disclosure

- Replaced the voluntary-student-report footer with an explicit statement that
  the data is fabricated/synthetic and used for demonstration only, representing
  neither actual student reports nor measured campus Wi-Fi performance.
- Verification: Python syntax checked; dataset unchanged.

## October 25, 2026 - Generated-data wording

- Changed the footer wording to "generated survey data" while retaining the
  demonstration-only disclosure. Verification: Python syntax checked.

## October 25, 2026 - Data privacy footer note

- Added the requested statement: "For data privacy reasons, data was generated."
- Retained the demonstration-only disclosure. Python syntax verified.

## October 25, 2026 - Simplify remaining rating axis titles

- Removed parenthesized 1-5 ranges from Average rating and Satisfaction rating
  axis titles. Kept numeric scales and chart descriptions unchanged.
- Verification: Python syntax checked.

## October 25, 2026 - Remove satisfaction location axis title

- Removed Campus location beneath the satisfaction box plot; location tick
  labels and data remain unchanged. Python syntax verified.

## October 25, 2026 - Yellow box plot whiskers

- Changed box plot lines to yellow, including whiskers, caps, median, and
  box outlines (Plotly uses one shared line color). Retained lavender fills.
- Verification: Python syntax checked.

## October 25, 2026 - Revert yellow box plot lines

- Restored the previous purple whiskers, caps, outlines, and median lines.
- Verification: Python syntax checked; data and fills unchanged.

## October 25, 2026 - Explicit scale on top averages

- Changed the three top average values from "/ 5" to "out of 5" for speed,
  reliability, and satisfaction. Calculations unchanged.
- Verification: Python syntax checked; confirmed all three metric formats updated.

## October 25, 2026 - Revert top average wording

- Restored the three top averages to the previous "/ 5" format.
- Verification: Python syntax checked; calculations unchanged.

## October 25, 2026 - Hide top navigation panel

- Hid the Streamlit top navigation/header bar. Dashboard hero and filters retained.
- Verification: checked the header selector and display rule.

## October 25, 2026 - Periwinkle average speed bars

- Changed average speed bars to Periwinkle (`#CDC1FF`) from the chosen palette.
- Verification: Python syntax checked; ratings and reliability color unchanged.

## October 25, 2026 - Richer periwinkle speed bars

- Deepened average speed bars from `#CDC1FF` to `#A594F9`.
- Verification: Python syntax checked; chart values unchanged.

## October 25, 2026 - Rich periwinkle Phone slice

- Changed the Phone donut slice to rich periwinkle (`#7371FC`).
- Verification: Python syntax checked; other device colors and values unchanged.

## October 25, 2026 - Coordinated periwinkle device slices

- Shifted Tablet to deep periwinkle (`#211452`) and Laptop to pale periwinkle
  (`#E0DFFE`), preserving their dark/light tones. Phone remains `#7371FC`.
- Verification: Python syntax checked; device counts unchanged.

## October 25, 2026 - Match heatmap to device periwinkles

- Applied deep `#211452`, rich `#7371FC`, and pale `#E0DFFE` periwinkle as
  heatmap color stops from low to high ratings; kept the 1-5 scale and data.
- Verification: Python syntax checked.

## October 25, 2026 - Extra-dark low heatmap ratings

- Darkened low and lower-middle heatmap ratings to near-black periwinkle,
  keeping rich/pale periwinkle for higher ratings and the fixed 1-5 scale.
- Verification: Python syntax checked; rating data unchanged.

## October 25, 2026 - Unified periwinkle theme

- Shifted purple surfaces, charts, badges, decorations, and native theme colors
  to a consistent periwinkle hue while preserving each color's lightness,
  saturation, and transparency. Kept neutral text/shadows unchanged.
- Left all yellow/gold accents, including reliability bars, untouched.
- Verification: checked yellow color literals remained identical and Streamlit
  AppTest rendered all four charts and four metrics without errors.

## October 25, 2026 - Chart descriptions below graphs

- Moved all four chart descriptions beneath their graphs, retaining headings
  above and preserving the wording, data, and filters.
- Verification: Python syntax and Streamlit four-chart rendering passed.

## October 25, 2026 - Restore chart description placement

- Reverted the last placement change; chart descriptions are above graphs again.
- Verification: Python syntax checked; all four captions restored below headings.

## October 25, 2026 - Smaller description text

- Reduced description/caption text from the default 14px to 10px (three points
  smaller), preserving titles, chart labels, and content.
- Verification: checked scoped caption CSS rule.

## October 25, 2026 - Increase description text by 2.5 points

- Increased description/caption font size from 10px by 2.5pt (about 13.33px).
- Verification: checked scoped caption CSS; titles and chart labels unchanged.

## October 25, 2026 - Dashboard polish

- Refined chart heading/caption alignment, hero spacing, comment padding,
  dropdown hover/focus states, metric numerals, and small-screen typography.
- Added keyboard focus glow for charts and corrected the misencoded page icon.
- Preserved current colors, wording, data, disabled tooltips, and animations.
- Verification: compared application ASTs (excluding presentation keys/icon)
  to confirm content/calculations unchanged; Streamlit AppTest checked four
  charts/four metrics, top-three comments, location selection, and combined filters.

## October 25, 2026 - Remove parenthetical dashboard wording

- Removed parenthesized wording from chart descriptions, comment introduction,
  and the survey-preview label. Displayed comment percentages without parentheses
  so statistics remain available. Source comment content unchanged.
- Verification: Streamlit AppTest rendered without exceptions and checked
  captions/expander labels contain no parentheses.

## October 25, 2026 - Distinct, approachable section descriptions

- Rewrote each section's description to explain its unique purpose in concise,
  conversational language. Removed repeated filter explanations and combined
  redundant generated-data footer sentences.
- Clarified generated-data provenance in the hero subtitle/badge; section
  titles, chart values, source data, and filtering remain unchanged.
- Verification: Streamlit AppTest rendered all four charts and three comments.

## October 25, 2026 - Descriptive survey analysis

- Added the supplied location, correlation, frequent-issue, device, and issue-type
  analyses as a reusable script and saved a demonstration analysis report.
- Preserved literal None issue categories and documented missing-value
  denominators and Pearson correlation limitations for generated ordinal data.
- Verification: counts total 1,000; issue shares sum to 100% before rounding;
  None category retained; frequent-issue share is 30.6%. Source data unchanged.

## October 25, 2026 - Filter-linked descriptive analysis in dashboard

- Integrated location counts/averages, Pearson rating correlations, device
  satisfaction, frequent-issue percentage, and stacked issue-type percentages
  in a four-tab analysis section matching the arcade theme.
- Shared analysis logic between CLI and dashboard. Preserved literal None
  issue types during dashboard CSV loading so no-issue responses are included.
- Added generated-data context and missing-value/correlation limitations.
- Verification: Streamlit AppTest checked 1,000 response/rating totals, 3.84
  Trinity Center satisfaction, 0.736 reliability/satisfaction correlation,
  30.6% frequent issues, five chart renders, and combined-filter counts/rates.

## October 25, 2026 - Shorter issue chart axis title

- Removed Responses from the issue bar chart axis title, retaining %.
- Verification: Python syntax checked; data unchanged.

## October 25, 2026 - Combined line and bar analysis

- Added a filter-linked location chart with periwinkle response-count bars
  and a pale yellow average-satisfaction line in the Location averages tab.
- Labeled independent axes; satisfaction retains a fixed 1-5 scale. Line joins
  location categories for comparison and does not represent a time trend.
- Verification: Streamlit AppTest checked combined traces, satisfaction axis,
  and successful rendering after combined location/device/time filters.

## October 25, 2026 - Deeper filter-linked survey analysis

- Added reusable, non-mutating calculations in `utils/analysis.py` for Pearson
  correlations with paired sample sizes, complete issue-frequency distributions
  by location, device satisfaction with valid-rating counts, and multivariable
  OLS relating speed and reliability to satisfaction.
- Added a separate styled four-tab section with a correlation heatmap, stacked
  frequency comparison, device satisfaction bars, regression coefficients,
  in-sample R squared, and recorded-vs-fitted scatter with a reference diagonal.
- Preserved existing charts, filters, palette, and animations. All new views
  use the existing filtered dataframe. Original CSVs were not modified.
- Reported denominators/exclusions, undefined correlations, insufficient samples,
  rank-deficient predictors, and constant outcomes; no rating imputation.
- Explained results in plain language and explicitly labeled synthetic data,
  noncausal relationships, ordinal-rating limitations, and in-sample model fit.
- Verification: eight unit tests passed; Streamlit AppTest rendered ten charts,
  checked combined filters, and handled a two-row and empty selection. Verified
  both original CSV copies match committed contents after newline normalization.

## October 25, 2026 - Unique keys for deeper analysis charts

- Updated render_deeper_chart to accept a required key and pass it directly
  to st.plotly_chart; assigned six unique, stable keys to its callers.
- Finished visual Rating relationships and Device satisfaction tabs with
  sample-size tables, preserving existing styling and calculations.
- Verification: Streamlit AppTest rendered twelve charts and combined filters
  without exceptions or duplicate chart element IDs.

## October 25, 2026 - Prevent duplicate Plotly element IDs

- Audited every st.plotly_chart call and both rendering helpers. Both helpers
  now require a key and forward it explicitly; all twelve chart instances
  supply distinct stable names independent of filtered data.
- Kept all existing visualizations, styling, filtering, and calculations.
- Added regression tests checking all chart call sites, unique keys, twelve
  rendered charts, repeat renders, and combined filter changes.
- Verification: all ten tests passed, including Streamlit AppTest with no
  duplicate element IDs or rendering exceptions.

## October 25, 2026 - Consistent deeper-analysis legends

- Matched deeper-chart legends to upper charts: purple panels, lavender
  outlines, white 13px Space Mono labels, and constant-size legend symbols.
- Matched heatmap colorbar typography, outline, and thickness without changing
  correlation ranges or ticks. Preserved unique keys and data.
- Verification: Streamlit AppTest rendered without errors and checked legend
  background/border styling on deeper charts.

## October 26, 2026 - Consolidate analysis sections

- Removed the separate A deeper look at Wi-Fi experiences section and its
  three extra comparison charts; retained the existing Explore results visuals.
- Moved regression intact into a fifth Explore the survey results tab, keeping
  sample sizes, filter linkage, synthetic-data disclosure, and noncausal caveats.
- Removed unused section CSS/imports and adjusted chart identity expectations
  to the nine remaining charts, preserving their stable keys.
- Verification: Streamlit AppTest confirmed five tabs, regression placement,
  nine charts, and no rendering exceptions; complete test suite run below.
