"""Reproducible survey cleaning. Run: python -m utils.clean_survey INPUT."""
import argparse
import hashlib
import json
import re
from pathlib import Path

import pandas as pd

from utils.data_loader import REQUIRED_COLUMNS, RATING_COLUMNS

# Provisional vocabulary from the supplied starter dataset, not a survey codebook.
CATEGORIES = {
    "location": ["Main", "Cuvilly", "Paden", "Trinity Center", "Kerby"],
    "device_type": ["Laptop", "Phone", "Tablet"],
    "issue_frequency": ["Never", "Rarely", "Sometimes", "Often", "Always"],
    "issue_type": ["None", "Dropped connection", "Slow connection", "Weak signal", "Unable to connect"],
    "time_period": ["Morning", "Afternoon", "Evening"],
    "student_year": ["First year", "Sophomore", "Junior", "Senior", "Graduate"],
}


def clean_survey(source, output, report_path):
    """Write a cleaned copy and a JSON audit report without modifying source.

    Blank ratings remain missing; malformed/out-of-range ratings become missing.
    Unknown categories become missing. Rows with missing/invalid IDs or any
    repeated ID are excluded (all members, so conflicting responses are not chosen).
    Row numbers in the report are CSV record numbers, including the header as 1.
    """
    source, output, report_path = map(Path, (source, output, report_path))
    paths = [p.resolve() for p in (source, output, report_path)]
    if len(set(paths)) != 3:
        raise ValueError("Source, cleaned output, and report must be distinct files.")
    if output.exists() or report_path.exists():
        raise FileExistsError("Outputs already exist; choose new paths to preserve earlier artifacts.")
    original_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    raw = pd.read_csv(source, dtype="string", keep_default_na=False, encoding="utf-8-sig")
    if set(raw.columns) != REQUIRED_COLUMNS or len(raw.columns) != 11:
        raise ValueError(f"Expected exactly the 11 survey columns; found {list(raw.columns)}")
    cleaned = raw.copy()
    report = {
        "source": str(source.resolve()), "source_sha256": original_hash,
        "input_rows": len(raw), "input_columns": len(raw.columns),
        "expected_shape": [1000, 11], "expected_shape_matches": raw.shape == (1000, 11),
        "category_policy": "Provisional explicit vocabulary from starter dataset; confirm against survey codebook before using new categories.",
        "valid_categories": CATEGORIES,
        "policies": [
            "Only blank/whitespace-only fields count as missing; literal None is a valid issue_type.",
            "Trim surrounding whitespace; normalize category case and internal whitespace to explicit vocabulary.",
            "Preserve comment content except surrounding whitespace; do not infer missing text.",
            "Ratings must be whole numbers 1-5; invalid ratings become missing, never imputed.",
            "Unknown categories become missing, not guessed.",
            "Exclude missing/invalid positive integer response IDs and ALL rows sharing a numeric ID.",
            "Retain otherwise valid rows with missing fields; comments are optional.",
        ],
        "missing_before": {}, "text_changes": {}, "invalid_ratings": {},
        "unknown_categories": {}, "exclusions": [],
    }

    def records(mask):
        return (raw.index[mask] + 2).tolist()

    def issues(column, mask):
        return [{"csv_record": int(i + 2), "original_value": str(raw.at[i, column])}
                for i in raw.index[mask]]

    for column in raw:
        trimmed = raw[column].str.strip()
        report["missing_before"][column] = int(trimmed.eq("").sum())
        cleaned[column] = trimmed.mask(trimmed.eq(""), pd.NA)
        report["text_changes"][column] = records(raw[column].ne(trimmed))

    for column, allowed in CATEGORIES.items():
        mapping = {re.sub(r"\s+", " ", v).casefold(): v for v in allowed}
        normalized = cleaned[column].str.replace(r"\s+", " ", regex=True).str.casefold().map(mapping).astype("string")
        unknown = cleaned[column].notna() & normalized.isna()
        report["unknown_categories"][column] = issues(column, unknown)
        changed = normalized.notna() & raw[column].ne(normalized).fillna(False)
        report["text_changes"][column] = records(changed)
        cleaned[column] = normalized

    for column in RATING_COLUMNS:
        numbers = pd.to_numeric(cleaned[column], errors="coerce")
        valid = numbers.between(1, 5) & numbers.mod(1).eq(0)
        invalid = cleaned[column].notna() & ~valid.fillna(False)
        report["invalid_ratings"][column] = issues(column, invalid)
        cleaned[column] = numbers.where(valid).astype("Int64")

    # Use Python integers to avoid rounding large identifiers through float64.
    ids = pd.Series([
        int(value) if pd.notna(value) and re.fullmatch(r"[0-9]+", value) else None
        for value in cleaned["response_id"]
    ], index=cleaned.index, dtype="object")
    valid_ids = ids.map(lambda value: value is not None and pd.notna(value) and value > 0)
    duplicate_ids = ids.duplicated(keep=False) & valid_ids
    report["duplicate_response_ids"] = sorted({str(v) for v in ids[duplicate_ids]})
    report["duplicate_id_records"] = records(duplicate_ids)
    report["exact_duplicate_rows"] = int(raw.duplicated().sum())
    for i in raw.index[~valid_ids | duplicate_ids]:
        report["exclusions"].append({
            "csv_record": int(i + 2), "response_id": str(raw.at[i, "response_id"]),
            "reason": "duplicate_response_id" if duplicate_ids.at[i] else "missing_or_invalid_response_id",
        })
    cleaned["response_id"] = ids.map(lambda value: str(value) if pd.notna(value) else pd.NA).astype("string")
    cleaned = cleaned.loc[valid_ids & ~duplicate_ids].copy()
    report["output_rows"] = len(cleaned)
    report["excluded_rows"] = len(raw) - len(cleaned)
    report["missing_after"] = {c: int(cleaned[c].isna().sum()) for c in cleaned}
    report["cleaned_csv"] = str(output.resolve())
    report["source_unchanged"] = hashlib.sha256(source.read_bytes()).hexdigest() == original_hash
    if not report["source_unchanged"]:
        raise RuntimeError("Source changed during processing; no outputs written.")
    for path in (output, report_path):
        path.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8", newline="") as handle:
        cleaned.to_csv(handle, index=False)
    report["cleaned_sha256"] = hashlib.sha256(output.read_bytes()).hexdigest()
    with report_path.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    return cleaned, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, default=Path("data/wifi_survey_cleaned.csv"))
    parser.add_argument("--report", type=Path, default=Path("reports/data_quality_report.json"))
    args = parser.parse_args()
    _, report = clean_survey(args.source, args.output, args.report)
    print(f"Inspected {report['input_rows']} rows / {report['input_columns']} columns; retained {report['output_rows']}, excluded {report['excluded_rows']}.")


if __name__ == "__main__":
    main()
