"""Descriptive analysis of generated survey data; run from any directory."""
from pathlib import Path
import argparse
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def analyze(source):
    # Preserve the literal issue category "None"; only empty cells are missing.
    df = pd.read_csv(source, keep_default_na=False, na_values=[""])
    return analyze_frame(df)


def analyze_frame(df):
    """Apply the same analysis to an already-filtered dashboard dataframe."""
    location_analysis = df.groupby("location").agg(
        responses=("response_id", "count"),
        avg_satisfaction=("satisfaction_rating", "mean"),
        avg_reliability=("reliability_rating", "mean"),
    )
    correlations = df[["speed_rating", "reliability_rating", "satisfaction_rating"]].corr()
    known_frequency = df["issue_frequency"].dropna()
    frequent_issues = known_frequency.isin(["Often", "Always"]).mean() * 100
    device_analysis = df.groupby("device_type")["satisfaction_rating"].agg(["mean", "count"])
    issue_analysis = pd.crosstab(df["location"], df["issue_type"], normalize="index") * 100
    return location_analysis, correlations, frequent_issues, device_analysis, issue_analysis


def format_report(results):
    locations, correlations, frequent, devices, issues = results
    return "\n\n".join([
        "GENERATED SURVEY DATA - DEMONSTRATION ANALYSIS\n"
        "These associations describe generated records, not actual campus conditions.\n"
        "Correlations are Pearson correlations of numeric ordinal ratings; they do not establish causation.",
        "SATISFACTION BY LOCATION\n" + locations.round(2).to_string(),
        "CORRELATIONS\n" + correlations.round(3).to_string(),
        f"Frequent issues (Often or Always, among known frequencies): {frequent:.1f}%",
        "SATISFACTION BY DEVICE\n" + devices.round(2).to_string(),
        "ISSUE TYPES BY LOCATION (%)\n" + issues.round(1).to_string(),
        "METHOD NOTES\nMissing ratings are not imputed; means/correlations use available ratings.\n"
        "Device counts count available satisfaction ratings; location counts count response IDs.\n"
        "Issue percentages use responses with a known location and issue type, including the literal None category.\n"
        "Percentages may not sum to 100 after rounding.",
    ]) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT / "data/wifi_survey_synthetic.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "reports/survey_analysis.txt")
    args = parser.parse_args()
    report = "\n".join(line.rstrip() for line in format_report(analyze(args.source)).splitlines()) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as output:
        output.write(report)
    print(report)


if __name__ == "__main__":
    main()
