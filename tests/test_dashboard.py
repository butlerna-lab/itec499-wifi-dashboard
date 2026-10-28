"""CP-4 Sprint 1 acceptance tests for the existing standalone HTML dashboard."""
from collections import Counter
from contextlib import ExitStack
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

from survey_dashboard import ROOT, FIELDS, RATINGS, clean_rows, dashboard, load_rows, summarize

CSV = ROOT / 'wifi_survey_synthetic.csv'
BUILDINGS = {'Paden', 'Main', 'Cuvilly', 'Trinity Center', 'Kerby'}


def run_app(*arguments):
    return subprocess.run(
        [sys.executable, str(ROOT / 'wifi sat.capstone'), *map(str, arguments)],
        cwd=ROOT, capture_output=True, text=True, encoding='utf-8', timeout=30,
    )


def embedded_rows(html):
    match = re.search(r'<script id="survey-data" type="application/json">(.*?)</script>', html, re.S)
    return json.loads(match.group(1))


class DashboardAcceptanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Independent CSV reader supplies expected values, not application results.
        with CSV.open(newline='', encoding='utf-8-sig') as source:
            reader = csv.DictReader(source)
            cls.headers = reader.fieldnames
            cls.raw = list(reader)
        cls.rows = load_rows(CSV)

    def test_ac01_csv_loading(self):
        """AC-01: Read all 1,000 responses from the supplied CSV."""
        self.assertEqual(len(self.raw), 1000)
        self.assertEqual(len(self.rows), len(self.raw))

    def test_ac02_required_columns_without_old_network_fields(self):
        """AC-02: Actual survey fields suffice; obsolete network fields are absent."""
        required = {'location', 'device_type', 'speed_rating', 'reliability_rating',
                    'satisfaction_rating', 'issue_frequency', 'issue_type'}
        self.assertTrue(required.issubset(self.headers))
        self.assertTrue(required.issubset(FIELDS))
        self.assertTrue({'ssid', 'signal_strength', 'band'}.isdisjoint(self.headers))
        self.assertTrue({'ssid', 'signal_strength', 'band'}.isdisjoint(FIELDS))
        self.assertEqual(len(embedded_rows(dashboard(self.rows))), 1000)

    def test_ac03_independent_satisfaction_average(self):
        """AC-03: Satisfaction uses all valid responses, not a top-25 subset."""
        expected = sum(float(row['satisfaction_rating']) for row in self.raw) / len(self.raw)
        self.assertAlmostEqual(summarize(self.rows)['satisfaction_rating'], expected)
        self.assertAlmostEqual(expected, 3.212)

    def test_ac04_speed_reliability_and_rating_scale(self):
        """AC-04: Speed/reliability are correctly averaged 1–5 ratings."""
        for key, expected in [('speed_rating', 3.234), ('reliability_rating', 3.229)]:
            with self.subTest(rating=key):
                independent = sum(float(row[key]) for row in self.raw) / len(self.raw)
                self.assertAlmostEqual(summarize(self.rows)[key], independent)
                self.assertAlmostEqual(independent, expected)
                self.assertTrue(all(1 <= row[key] <= 5 for row in self.rows))
                boundaries = clean_rows([{key: 1}, {key: 5}, {key: 0}, {key: 6}])
                self.assertEqual([row[key] for row in boundaries], [1, 5, None, None])
        html = dashboard(self.rows)
        self.assertIn('Perceived speed rating', html)
        self.assertIn('not Mbps', html)
        self.assertNotIn('speed_mbps', html)

    def test_ac05_building_level_averages(self):
        """AC-05: All five buildings retain their records and correct averages."""
        self.assertEqual({row['location'] for row in self.rows}, BUILDINGS)
        expected_counts = {'Paden': 211, 'Main': 229, 'Cuvilly': 222,
                           'Trinity Center': 189, 'Kerby': 149}
        self.assertEqual(Counter(row['location'] for row in self.rows), expected_counts)
        for building in BUILDINGS:
            raw = [row for row in self.raw if row['location'] == building]
            actual = summarize([row for row in self.rows if row['location'] == building])
            for key in RATINGS:
                with self.subTest(building=building, rating=key):
                    self.assertAlmostEqual(actual[key], sum(float(row[key]) for row in raw) / len(raw))
        # AC-08 additionally checks the actual JavaScript-rendered building bars.

    def test_ac06_html_generation_structure(self):
        """AC-06: CLI produces HTML with four overview cards, seven charts, and table."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'wifi_survey_dashboard.html'
            result = run_app('--output', output)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(output.is_file())
            html = output.read_text(encoding='utf-8')
            self.assertTrue(html.startswith('<!doctype html>'))
            for identifier in ['overall-metrics', 'satisfaction-chart', 'speed-chart',
                               'reliability-chart', 'issues-chart', 'frequency-chart',
                               'device-chart', 'time-chart', 'survey-table']:
                self.assertIn(f'id="{identifier}"', html)
            self.assertEqual(html.count('<th scope="col">'), 8)
            self.assertEqual(len(embedded_rows(html)), 1000)
            self.assertNotIn('__SURVEY_DATA__', html)
        # AC-08 verifies that JS fills these placeholders with usable data.

    def test_ac07_missing_invalid_and_empty_inputs(self):
        """AC-07: Clear CLI errors; empty data and invalid ratings never become zero."""
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'input.csv'
            output = Path(directory) / 'output.html'
            with self.subTest(case='missing file'):
                result = run_app('--csv', source, '--output', output)
                self.assertEqual(result.returncode, 1)
                self.assertIn('Could not create dashboard:', result.stderr)
                self.assertNotIn('Traceback', result.stderr)
                self.assertFalse(output.exists())
            for name, content in [('missing headers', 'location\nMain\n'), ('zero-byte file', '')]:
                with self.subTest(case=name):
                    source.write_text(content, encoding='utf-8')
                    result = run_app('--csv', source, '--output', output)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn('Missing CSV columns:', result.stderr)
                    self.assertFalse(output.exists())
            with self.subTest(case='header-only dataset'):
                source.write_text(','.join(FIELDS) + '\n', encoding='utf-8')
                result = run_app('--csv', source, '--output', output)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(embedded_rows(output.read_text(encoding='utf-8')), [])
                self.assertTrue(all(summarize([])[key] is None for key in RATINGS))
            for key in RATINGS:
                with self.subTest(case='invalid ratings', rating=key):
                    values = ['', None, 'bad', 'NaN', 'inf', '-inf', 0, -1, 6, 1, 5]
                    cleaned = clean_rows([{key: value} for value in values])
                    self.assertEqual(len(cleaned), len(values))
                    self.assertEqual([row[key] for row in cleaned], [None] * 9 + [1, 5])
                    self.assertEqual(summarize(cleaned)[key], 3)

    def test_ac08_real_browser_filters_metrics_and_charts(self):
        """AC-08: Execute JS in Edge and verify all 24 filter combinations."""
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            self.skipTest('Browser verification not executed: install requirements-test.txt and Edge.')
        with tempfile.TemporaryDirectory() as directory, sync_playwright() as playwright, ExitStack() as cleanup:
            output = Path(directory) / 'dashboard.html'
            output.write_text(dashboard(self.rows), encoding='utf-8')
            browser = playwright.chromium.launch(channel='msedge', headless=True)
            # Close the browser before Playwright shuts down its event loop.
            cleanup.callback(browser.close)
            page = browser.new_page(viewport={'width': 1440, 'height': 1000})
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto(output.as_uri())
            page.wait_for_selector('#survey-table tr')
            overall = page.locator('#overall-metrics .metric').all_text_contents()
            self.assertEqual(overall, ['1,000', '3.21', '3.23', '3.23'])
            for building in ['', *sorted(BUILDINGS)]:
                for device in ['', 'Laptop', 'Phone', 'Tablet']:
                    with self.subTest(building=building or 'All', device=device or 'All'):
                        page.select_option('#building', building)
                        page.select_option('#device', device)
                        expected = [row for row in self.raw
                                    if (not building or row['location'] == building)
                                    and (not device or row['device_type'] == device)]
                        values = [f'{len(expected):,}'] + [f'{sum(float(row[key]) for row in expected)/len(expected):.2f}' for key in RATINGS]
                        self.assertEqual(page.locator('#selected-metrics .metric').all_text_contents(), values)
                        self.assertEqual(page.locator('#overall-metrics .metric').all_text_contents(), overall)
                        actual_ids = page.locator('#survey-table tr td:first-child').all_text_contents()
                        self.assertEqual(actual_ids, [row['response_id'] for row in expected])
                        # Inspect actual rendered labels, numbers, sample sizes, and bar widths.
                        for chart, group_key, rating in [
                            ('satisfaction-chart', 'location', 'satisfaction_rating'),
                            ('speed-chart', 'location', 'speed_rating'),
                            ('reliability-chart', 'location', 'reliability_rating'),
                            ('device-chart', 'device_type', 'satisfaction_rating'),
                            ('time-chart', 'time_period', 'satisfaction_rating'),
                            ('issues-chart', 'issue_type', None),
                            ('frequency-chart', 'issue_frequency', None),
                        ]:
                            bars = page.locator(f'#{chart} .bar-row').evaluate_all("nodes=>nodes.map(n=>({label:n.children[0].textContent,value:n.children[2].firstChild.textContent,sample:n.querySelector('.sample')?.textContent,width:parseFloat(n.querySelector('.bar').style.width)}))")
                            labels = {row[group_key] for row in expected}
                            self.assertEqual({bar['label'] for bar in bars}, labels)
                            maximum = max(Counter(row[group_key] for row in expected).values())
                            for bar in bars:
                                group = [row for row in expected if row[group_key] == bar['label']]
                                value = sum(float(row[rating]) for row in group)/len(group) if rating else len(group)
                                self.assertEqual(bar['value'], f'{value:.2f}' if rating else f'{value:,}')
                                self.assertAlmostEqual(bar['width'], 100*value/(5 if rating else maximum), places=3)
                                if rating:
                                    self.assertEqual(bar['sample'], f'n={len(group)}')
            page.click('#reset')
            self.assertEqual(page.input_value('#building'), '')
            self.assertEqual(page.input_value('#device'), '')
            self.assertEqual(page.locator('#survey-table tr').count(), 1000)
            self.assertIn('Dropped connection: 221', page.locator('#complaints').inner_text())
            page.set_viewport_size({'width': 390, 'height': 844})
            self.assertTrue(page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
            # Exercise invalid/missing ratings, no-match selection, and header-only data in JS.
            output.write_text(dashboard([{'location': 'Main', 'device_type': 'Phone', 'speed_rating': 'bad'}]), encoding='utf-8')
            page.reload()
            self.assertEqual(page.locator('#selected-metrics .metric').all_text_contents(), ['1', 'Unavailable', 'Unavailable', 'Unavailable'])
            self.assertIn('Unavailable', page.locator('#survey-table').inner_text())
            page.select_option('#building', 'Paden')
            self.assertIn('No responses match', page.locator('#survey-table').inner_text())
            page.click('#reset')
            self.assertEqual(page.locator('#survey-table tr').count(), 1)
            output.write_text(dashboard([]), encoding='utf-8')
            page.reload()
            self.assertEqual(page.locator('#overall-metrics .metric').all_text_contents(), ['0', 'Unavailable', 'Unavailable', 'Unavailable'])
            self.assertIn('No responses match', page.locator('#survey-table').inner_text())
            self.assertEqual(errors, [])

    def test_ac09_integrity_and_csv_unchanged(self):
        """AC-09: IDs/records remain ordered, unique, complete; CSV bytes are untouched."""
        before = hashlib.sha256(CSV.read_bytes()).hexdigest()
        original_ids = [row['response_id'] for row in self.raw]
        self.assertEqual(len(set(original_ids)), 1000)
        embedded = embedded_rows(dashboard(self.rows))
        self.assertEqual([row['response_id'] for row in embedded], original_ids)
        self.assertEqual(embedded, self.rows)
        with tempfile.TemporaryDirectory() as directory:
            result = run_app('--output', Path(directory) / 'dashboard.html')
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(hashlib.sha256(CSV.read_bytes()).hexdigest(), before)

    def test_ac10_complete_application_from_project_directory(self):
        """AC-10: Real project command succeeds and creates the default HTML artifact."""
        before = hashlib.sha256(CSV.read_bytes()).hexdigest()
        result = run_app()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Processed 1,000 survey responses.', result.stdout)
        self.assertNotIn('Traceback', result.stderr)
        output = ROOT / 'wifi_survey_dashboard.html'
        self.assertTrue(output.is_file())
        self.assertEqual(len(embedded_rows(output.read_text(encoding='utf-8'))), 1000)
        self.assertEqual(hashlib.sha256(CSV.read_bytes()).hexdigest(), before)


if __name__ == '__main__':
    unittest.main(verbosity=2)
