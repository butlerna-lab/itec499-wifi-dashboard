"""Pure, non-mutating calculations for filter-linked generated survey analysis."""
import numpy as np
import pandas as pd

RATINGS = ["speed_rating", "reliability_rating", "satisfaction_rating"]
FREQUENCIES = ["Never", "Rarely", "Sometimes", "Often", "Always"]


def valid_ratings(frame):
    """Treat invalid/missing ordinal ratings as missing, never impute them."""
    result = frame.reindex(columns=RATINGS).apply(pd.to_numeric, errors="coerce")
    return result.where(result.ge(1) & result.le(5) & result.mod(1).eq(0)).astype(float)


def correlation_analysis(frame):
    ratings = valid_ratings(frame)
    present = ratings.notna().astype(int)
    counts = present.T.dot(present)
    # Three paired values minimum; constant columns remain undefined.
    return ratings.corr(min_periods=3), counts


def issue_frequency_by_location(frame):
    """All five frequencies, with denominators excluding unknown/blank values."""
    rows = []
    for location, group in frame.dropna(subset=["location"]).groupby("location", sort=True):
        known = group["issue_frequency"].isin(FREQUENCIES)
        n = int(known.sum())
        for frequency in FREQUENCIES:
            count = int(group.loc[known, "issue_frequency"].eq(frequency).sum())
            rows.append(dict(location=location, frequency=frequency, count=count,
                             n=n, excluded=len(group)-n,
                             percentage=100*count/n if n else np.nan))
    return pd.DataFrame(rows, columns=["location", "frequency", "count", "n", "excluded", "percentage"])


def satisfaction_by_device(frame):
    data = frame[["device_type"]].copy()
    data["rating"] = valid_ratings(frame)["satisfaction_rating"]
    return data.groupby("device_type", sort=True).agg(
        responses=("rating", "size"), n=("rating", "count"), mean=("rating", "mean")
    ).reset_index()


def regression_analysis(frame):
    """Descriptive OLS: satisfaction ~ intercept + speed + reliability.

    Requires at least six complete rows, full design rank, and variable outcome.
    R-squared and predictions describe the fitted sample, not predictive validity.
    """
    ratings = valid_ratings(frame).dropna()
    n = len(ratings)
    result = dict(n=n, excluded=len(frame)-n, ok=False, reason="",
                  coefficients=None, r_squared=None, fitted=None)
    if n < 6:
        result["reason"] = "Select at least six responses with all three valid ratings."
        return result
    x = np.column_stack([np.ones(n), ratings[RATINGS[:2]].to_numpy()])
    if np.linalg.matrix_rank(x) < 3:
        result["reason"] = "Speed and reliability need independent variation; this selection cannot separate their relationships."
        return result
    y = ratings["satisfaction_rating"].to_numpy()
    if np.ptp(y) == 0:
        result["reason"] = "All satisfaction ratings are identical in this selection; a relationship cannot be estimated meaningfully."
        return result
    beta = np.linalg.lstsq(x, y, rcond=None)[0]
    predicted = x @ beta
    total = np.sum((y-y.mean())**2)
    fitted = ratings.copy()
    fitted["fitted_satisfaction"] = predicted
    result.update(ok=True, coefficients=pd.Series(beta, index=["Intercept", "Speed", "Reliability"]),
                  r_squared=float(1-np.sum((y-predicted)**2)/total), fitted=fitted)
    return result
