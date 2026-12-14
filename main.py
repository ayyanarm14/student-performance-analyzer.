"""main.py - runs Parts 3-7 end to end and writes all deliverables.

Run:  python main.py
"""
import os

import pandas as pd

import analysis as an
import charts
import loader
from loader import SUBJECTS
from models import build_students

HERE = os.path.dirname(os.path.abspath(__file__))
p = lambda f: os.path.join(HERE, f)


def main():
    raw = loader.load_csv(p("student_performance.csv"))
    dept = loader.load_csv(p("department_info.csv"))
    if raw is None or dept is None:
        return

    # ---- Part 5/6: first look and missing report BEFORE cleaning
    print("\n--- head / tail / info / describe (raw) ---")
    print(raw.head(), "\n", raw.tail(3))
    raw.info()
    print(raw.describe().round(2))
    print("\nShape:", raw.shape, "| unique counts:\n", raw.nunique())
    miss_before = an.missing_report(raw)
    print("\nMissing BEFORE cleaning:\n", miss_before)
    print("\nOutliers BEFORE cleaning (IQR):\n", an.iqr_outliers(raw, ["Study_Hours_Per_Week", "Statistics"] + SUBJECTS))

    # ---- Clean
    df, log = an.clean(raw)
    miss_after = an.missing_report(df)
    print("\nCleaning log:", log)
    print("Missing AFTER cleaning:", "none" if miss_after.empty else miss_after)
    print("Gender values now:", df["Gender"].value_counts().to_dict())
    print("Outliers AFTER (IQR):\n", an.iqr_outliers(df, ["Study_Hours_Per_Week", "Statistics"]))

    # ---- Merge, groupbys, top 10
    df = an.merge_departments(df, dept)
    print("\nTop 10 students:\n", an.top_students(df))
    for by in ("Department", "Section", "Gender"):
        print(f"\nBy {by}:\n", an.group_summary(df, by))

    # ---- NumPy
    arr, graced, np_info = an.numpy_demo(df)
    print("\nNumPy:", np_info)

    # ---- Statistics
    corr, cov = an.correlations(df)
    print("\nCorrelation:\n", corr, "\nCovariance:\n", cov)
    stats = an.describe_stats(df["Average"])
    print("\nAverage stats:", stats)

    # ---- OOP objects (Part 2) built from the cleaned data
    students = build_students(loader.to_records(df))
    n_top = sum(type(s).__name__ == "TopperStudent" for s in students)
    print(f"\nOOP: {len(students)} Student objects, {n_top} are TopperStudent. e.g. {students[0]} -> {students[0].get_remark()}")

    # ---- Insights
    risk = an.at_risk(df)
    dept_tbl = an.group_summary(df, "Department")
    subj_mean = df[SUBJECTS].mean().round(2).sort_values()
    net = df.groupby("Internet_Access")["Average"].mean().round(2)
    low_att = df[df["Attendance_Pct"] < 75]["Average"].mean()
    high_att = df[df["Attendance_Pct"] >= 85]["Average"].mean()
    insights = {
        "attendance_vs_average_corr": float(corr.loc["Attendance_Pct", "Average"]),
        "study_hours_vs_average_corr": float(corr.loc["Study_Hours_Per_Week", "Average"]),
        "avg_if_attendance_below_75": round(float(low_att), 2),
        "avg_if_attendance_85_plus": round(float(high_att), 2),
        "best_department": dept_tbl.index[0],
        "best_department_avg": float(dept_tbl["avg_marks"].iloc[0]),
        "weakest_department": dept_tbl.index[-1],
        "weakest_department_avg": float(dept_tbl["avg_marks"].iloc[-1]),
        "weakest_subject": subj_mean.index[0],
        "subject_means": subj_mean.to_dict(),
        "internet_avg": net.to_dict(),
        "at_risk_count": int(len(risk)),
        "at_risk_avg_below_40": int((df["Average"] < 40).sum()),
        "at_risk_attendance_below_65": int((df["Attendance_Pct"] < 65).sum()),
        "at_risk_pct": round(len(risk) / len(df) * 100, 1),
        "at_risk_by_department": risk["Department"].value_counts().to_dict(),
        "pass_rate_pct": round(float((df["Result"] == "Pass").mean() * 100), 1),
    }
    print("\nInsights:", insights)

    # ---- Outputs
    out = df.copy()
    out["Exam_Date"] = out["Exam_Date"].dt.strftime("%Y-%m-%d")
    loader.save_csv(out, p("cleaned_students.csv"))
    loader.export_json({
        "cleaning_log": log,
        "rows": len(df),
        "grade_counts": df["Grade"].value_counts().to_dict(),
        "average_stats": stats,
        "numpy": np_info,
        "department_summary": dept_tbl.to_dict(orient="index"),
        "correlation": corr.to_dict(),
        "insights": insights,
    }, p("summary.json"))
    charts.dashboard(df, p("dashboard.png"))
    charts.outlier_boxplots(raw, df, p("outliers_before_after.png"))


if __name__ == "__main__":
    main()
