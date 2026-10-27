import csv
import json
from pathlib import Path
import re
import tempfile
import unittest

from survey_dashboard import ROOT, FIELDS, clean_rows, dashboard, load_rows, summarize


class HtmlDashboardTests(unittest.TestCase):
    def test_all_responses_and_independent_averages(self):
        rows = load_rows(ROOT / 'wifi_survey_synthetic.csv')
        self.assertEqual(len(rows), 1000)
        self.assertEqual(len({row['response_id'] for row in rows}), 1000)
        self.assertEqual({row['location'] for row in rows},
                         {'Paden', 'Main', 'Cuvilly', 'Trinity Center', 'Kerby'})
        expected = {'satisfaction_rating': 3.212, 'speed_rating': 3.234,
                    'reliability_rating': 3.229}
        summary = summarize(rows)
        with (ROOT / 'wifi_survey_synthetic.csv').open(newline='', encoding='utf-8-sig') as source:
            raw = list(csv.DictReader(source))
        for key, value in expected.items():
            self.assertAlmostEqual(summary[key], value)
            self.assertAlmostEqual(summary[key], sum(float(row[key]) for row in raw) / 1000)

    def test_invalid_ratings_do_not_become_zero_or_drop_rows(self):
        rows = clean_rows([{'speed_rating': bad, 'satisfaction_rating': '5',
                            'issue_type': 'None'} for bad in ['', 'nan', 'inf', '-1', '6', 'oops']])
        self.assertEqual(len(rows), 6)
        self.assertTrue(all(row['speed_rating'] is None for row in rows))
        self.assertEqual(summarize(rows)['satisfaction_rating'], 5)
        self.assertIsNone(summarize(rows)['speed_rating'])
        self.assertEqual(rows[0]['issue_type'], 'None')
        self.assertEqual(summarize([])['responses'], 0)

    def test_embedded_json_is_safe_and_complete(self):
        text = '</script><script>alert(1)</script>'
        html = dashboard([{'location': text}])
        self.assertNotIn(text, html)
        payload = re.search(r'type="application/json">(.*?)</script>', html, re.S).group(1)
        self.assertEqual(json.loads(payload)[0]['location'], text)
        self.assertNotIn('__SURVEY_DATA__', html)

    def test_missing_headers_and_empty_csv(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'survey.csv'
            path.write_text('location\nMain\n', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'Missing CSV columns'):
                load_rows(path)
            path.write_text(','.join(FIELDS) + '\n', encoding='utf-8')
            self.assertEqual(load_rows(path), [])
