"""analysis.py - Parts 4, 5, 6: NumPy, Pandas cleaning/analysis, EDA stats."""
import numpy as np
import pandas as pd

from loader import SUBJECTS
from models import calculate_grade

GRADE_ORDER = ["A", "B", "C", "D", "E", "F"]


# ---------------------------------------------------------------- Part 6
def missing_report(df):
    """Missing count and percent per column (only columns that have any)."""
    n = df.isna().sum()
    rep = pd.DataFrame({"missing": n, "percent": (n / len(df) * 100).round(2)})
    return rep[rep["missing"] > 0]


def iqr_bounds(series, k=1.5):
    q1, q3 = series.quantile(0.25), series.quantile(0.75)
    iqr = q3 - q1
    return q1 - k * iqr, q3 + k * iqr


def iqr_outliers(df, cols):
    """Outlier count and fences for each column using the IQR rule."""
    rows = {}
    for c in cols:
        lo, hi = iqr_bounds(df[c].dropna())
        mask = (df[c] < lo) | (df[c] > hi)
        rows[c] = {"lower": round(lo, 2), "upper": round(hi, 2), "outliers": int(mask.sum())}
    return pd.DataFrame(rows).T


# ---------------------------------------------------------------- Part 5
def clean(df):
    """Clean the raw data. Returns (clean_df, log_dict)."""
    log = {"rows_raw": len(df)}
    df = df.copy()

    # duplicates
    log["duplicates_removed"] = int(df.duplicated().sum())
    df = df.drop_duplicates().reset_index(drop=True)

    # text tidy-up
    for c in ["Name", "Gender", "Department", "Section", "Internet_Access",
              "Parental_Education", "Extracurricular"]:
        df[c] = df[c].astype("string").str.strip()
    df["Name"] = df["Name"].str.title()
    df["Gender"] = df["Gender"].str.title()          # male/FEMALE -> Male/Female
    df["Gender"] = df["Gender"].fillna("Unknown")
    df["Parental_Education"] = df["Parental_Education"].fillna("Unknown")

    # date text dd-mm-yyyy -> datetime
    df["Exam_Date"] = pd.to_datetime(df["Exam_Date"], format="%d-%m-%Y")

    # outliers. Study hours: negative values are impossible and the IQR rule
    # catches the extreme ones; both become missing and are imputed below.
    df.loc[df["Study_Hours_Per_Week"] < 0, "Study_Hours_Per_Week"] = np.nan
    lo, hi = iqr_bounds(df["Study_Hours_Per_Week"].dropna())
    mask = df["Study_Hours_Per_Week"] > hi
    log["study_hours_outliers_set_missing"] = int(mask.sum()) + int(
        (df["Study_Hours_Per_Week"] < lo).sum())
    df.loc[mask | (df["Study_Hours_Per_Week"] < lo), "Study_Hours_Per_Week"] = np.nan

    # Statistics marks are real marks, so extreme ones are capped (winsorised)
    lo, hi = iqr_bounds(df["Statistics"])
    log["statistics_outliers_capped"] = int(((df["Statistics"] < lo) | (df["Statistics"] > hi)).sum())
    df["Statistics"] = df["Statistics"].clip(lo, hi)

    # missing numeric values -> median (robust to outliers)
    num_cols = ["Attendance_Pct", "Study_Hours_Per_Week"] + SUBJECTS
    log["missing_filled"] = {c: int(df[c].isna().sum()) for c in num_cols if df[c].isna().any()}
    for c in num_cols:
        df[c] = df[c].fillna(df[c].median())
    df[SUBJECTS] = df[SUBJECTS].clip(0, 100).round(1)
    df["Study_Hours_Per_Week"] = df["Study_Hours_Per_Week"].round(1)

    # derived columns
    df["Total"] = df[SUBJECTS].sum(axis=1)
    df["Average"] = (df["Total"] / len(SUBJECTS)).round(2)
    df["Grade"] = df["Average"].apply(calculate_grade)
    df["Result"] = np.where(df["Average"] >= 40, "Pass", "Fail")

    log["rows_clean"] = len(df)
    return df, log


def merge_departments(df, dept):
    return df.merge(dept, on="Department", how="left")


def top_students(df, n=10):
    return df.sort_values("Average", ascending=False).head(n)[
        ["Student_ID", "Name", "Department", "Total", "Average", "Grade"]]


def group_summary(df, by):
    return (df.groupby(by)
              .agg(students=("Student_ID", "count"), avg_marks=("Average", "mean"),
                   avg_attendance=("Attendance_Pct", "mean"),
                   pass_rate=("Result", lambda s: (s == "Pass").mean() * 100))
              .round(2).sort_values("avg_marks", ascending=False))


def describe_stats(series):
    """mean, median, mode, variance, std and 25/50/75/90th percentiles."""
    out = {"mean": series.mean(), "median": series.median(), "mode": series.round(0).mode().iloc[0],
           "variance": series.var(), "std": series.std()}
    for p in (25, 50, 75, 90):
        out[f"p{p}"] = np.percentile(series, p)
    return {k: round(float(v), 2) for k, v in out.items()}


def at_risk(df):
    return df[(df["Average"] < 40) | (df["Attendance_Pct"] < 65)]


# ---------------------------------------------------------------- Part 4
def numpy_demo(df):
    """Convert the 5 subject columns to a 2D array and explore it."""
    arr = df[SUBJECTS].to_numpy()
    info = {"shape": arr.shape, "ndim": arr.ndim}
    reshaped = arr.reshape(50, 10, 5)               # 500x5 -> 50 groups of 10 students
    info["reshaped_shape"] = reshaped.shape
    info["mean_per_subject"] = dict(zip(SUBJECTS, arr.mean(axis=0).round(2)))
    info["max_per_subject"] = dict(zip(SUBJECTS, arr.max(axis=0)))
    info["min_per_subject"] = dict(zip(SUBJECTS, arr.min(axis=0)))
    info["mean_per_student_first5"] = arr.mean(axis=1)[:5].round(2).tolist()
    graced = np.minimum(arr + 5, 100)               # scalar broadcast, capped at 100
    info["grace_capped_cells"] = int((arr + 5 > 100).sum())
    info["mean_before_grace"] = round(float(arr.mean()), 2)
    info["mean_after_grace"] = round(float(graced.mean()), 2)
    per_subject_grace = np.array([5, 3, 5, 2, 0])   # (5,) broadcast across rows
    info["broadcast_row_vector_shape"] = (arr + per_subject_grace).shape
    return arr, graced, info


# ---------------------------------------------------------------- insights
def correlations(df):
    cols = ["Study_Hours_Per_Week", "Attendance_Pct", "Average"]
    return df[cols].corr().round(3), df[cols].cov().round(2)
