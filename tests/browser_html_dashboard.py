"""Optional browser checks: python tests/browser_html_dashboard.py (needs Playwright)."""
import csv
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from playwright.sync_api import sync_playwright
from survey_dashboard import ROOT, dashboard


with (ROOT / 'wifi_survey_synthetic.csv').open(newline='', encoding='utf-8-sig') as source:
    raw = list(csv.DictReader(source))

with sync_playwright() as p:
    browser = p.chromium.launch(channel='msedge', headless=True)
    page = browser.new_page(viewport={'width': 1440, 'height': 1000})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto((ROOT / 'wifi_survey_dashboard.html').as_uri())
    page.wait_for_selector('#survey-table tr')
    assert page.locator('#survey-table tr').count() == 1000
    assert page.locator('#overall-metrics .metric').all_text_contents() == ['1,000', '3.21', '3.23', '3.23']
    assert page.locator('.charts > section').count() == 7
    # Exercise every building/device combination against independently read CSV data.
    for building in ['', 'Paden', 'Main', 'Cuvilly', 'Trinity Center', 'Kerby']:
        for device in ['', 'Laptop', 'Phone', 'Tablet']:
            page.select_option('#building', building)
            page.select_option('#device', device)
            expected = [r for r in raw if (not building or r['location'] == building)
                        and (not device or r['device_type'] == device)]
            assert page.locator('#survey-table tr').count() == len(expected)
            assert page.locator('#selected-metrics .metric').first.inner_text() == f'{len(expected):,}'
            actual = page.evaluate("average(rows.filter(r=>(!$('building').value||r.location===$('building').value)&&(!$('device').value||r.device_type===$('device').value)), 'satisfaction_rating')")
            assert abs(actual - sum(float(r['satisfaction_rating']) for r in expected)/len(expected)) < 1e-10
            assert page.locator('#satisfaction-chart .bar-row').count() == len({r['location'] for r in expected})
            assert page.locator('#overall-metrics .metric').first.inner_text() == '1,000'
    page.click('#reset')
    assert page.locator('#survey-table tr').count() == 1000
    assert page.input_value('#building') == page.input_value('#device') == ''
    assert 'Dropped connection: 221' in page.locator('#complaints').inner_text()
    page.set_viewport_size({'width': 390, 'height': 844})
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    # Validate safe CSV text, missing data, a zero-match filter, and empty datasets.
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / 'edge.html'
        path.write_text(dashboard([{'location': 'Main', 'device_type': 'Phone',
                                   'issue_type': 'None', 'speed_rating': 'bad',
                                   'comments': '</script><script>alert(1)</script>'}]), encoding='utf-8')
        page.goto(path.as_uri())
        assert 'Unavailable' in page.locator('#survey-table').inner_text()
        page.select_option('#building', 'Paden')
        assert 'No responses match' in page.locator('#survey-table').inner_text()
        page.click('#reset')
        assert page.locator('#survey-table tr').count() == 1
        path.write_text(dashboard([]), encoding='utf-8')
        page.reload()
        assert page.locator('#overall-metrics .metric').first.inner_text() == '0'
        assert 'No responses match' in page.locator('#survey-table').inner_text()
    assert not errors, errors
    browser.close()
print('Browser checks passed: 24 filter combinations, averages, charts, reset, mobile layout, invalid/missing data, no-match and empty states; no JavaScript errors.')
