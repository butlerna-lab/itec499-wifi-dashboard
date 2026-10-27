"""Build a standalone HTML survey dashboard with the Python standard library."""
import argparse
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIELDS = ('response_id', 'location', 'device_type', 'speed_rating',
          'reliability_rating', 'satisfaction_rating', 'issue_frequency',
          'issue_type', 'time_period', 'student_year', 'comments')
RATINGS = ('satisfaction_rating', 'speed_rating', 'reliability_rating')


def clean_rows(rows):
    """Retain all responses; treat invalid ratings as missing, never zero."""
    result = []
    for row in rows:
        cleaned = {key: str(row.get(key) or '').strip() for key in FIELDS}
        for key in RATINGS:
            try:
                value = float(cleaned[key])
                cleaned[key] = value if math.isfinite(value) and 1 <= value <= 5 else None
            except (ValueError, TypeError):
                cleaned[key] = None
        result.append(cleaned)
    return result


def load_rows(path):
    with Path(path).open(newline='', encoding='utf-8-sig') as source:
        reader = csv.DictReader(source)
        missing = set(FIELDS) - set(reader.fieldnames or [])
        if missing:
            raise ValueError('Missing CSV columns: ' + ', '.join(sorted(missing)))
        return clean_rows(reader)


def summarize(rows):
    result = {'responses': len(rows)}
    for key in RATINGS:
        values = [row[key] for row in rows if row[key] is not None]
        result[key] = sum(values) / len(values) if values else None
    return result


def dashboard(rows):
    payload = json.dumps(clean_rows(rows), ensure_ascii=True, allow_nan=False)
    payload = payload.replace('<', '\\u003c')
    template = (ROOT / 'assets' / 'survey_dashboard.html').read_text(encoding='utf-8')
    return template.replace('__SURVEY_DATA__', payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv', type=Path, default=ROOT / 'wifi_survey_synthetic.csv')
    parser.add_argument('--output', type=Path, default=ROOT / 'wifi_survey_dashboard.html')
    args = parser.parse_args()
    try:
        rows = load_rows(args.csv)
        args.output.write_text(dashboard(rows), encoding='utf-8')
    except (OSError, ValueError) as exc:
        parser.exit(1, f'Could not create dashboard: {exc}\n')
    print(f'Processed {len(rows):,} survey responses.')
    print(json.dumps(summarize(rows), indent=2))
    print(f'Dashboard created: {args.output.resolve()}')


if __name__ == '__main__':
    main()
