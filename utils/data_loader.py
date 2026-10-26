from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {
    "response_id",
    "location",
    "device_type",
    "speed_rating",
    "reliability_rating",
    "satisfaction_rating",
    "issue_frequency",
    "issue_type",
    "time_period",
    "student_year",
    "comments",
}
RATING_COLUMNS = (
    "speed_rating",
    "reliability_rating",
    "satisfaction_rating",
)


def load_survey(path: Path) -> pd.DataFrame:
    """Load the provided survey CSV and validate the dashboard's expected fields."""
    if not path.is_file():
        raise FileNotFoundError(f"Dataset file does not exist: {path}")

    survey = pd.read_csv(path, keep_default_na=False, na_values=[""])
    missing_columns = REQUIRED_COLUMNS.difference(survey.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Dataset is missing required columns: {missing}")

    for column in RATING_COLUMNS:
        survey[column] = pd.to_numeric(survey[column], errors="coerce")
        invalid_ratings = survey[column].notna() & ~survey[column].between(1, 5)
        if invalid_ratings.any():
            raise ValueError(f"Ratings in {column} must be between 1 and 5.")

    return survey
