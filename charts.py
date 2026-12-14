"""charts.py - Part 7: Matplotlib dashboard (+ outlier box plots for Part 6)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from loader import SUBJECTS
from analysis import GRADE_ORDER

COLORS = ["#4C78A8", "#F58518", "#54A24B", "#E45756", "#72B7B2", "#B279A2"]


def dashboard(df, path="dashboard.png"):
    fig, ax = plt.subplots(2, 3, figsize=(18, 10))
    fig.suptitle("Student Performance Dashboard", fontsize=20, fontweight="bold")

    # 1 Bar: average marks by department
    dept = df.groupby("Department")["Average"].mean().sort_values(ascending=False)
    bars = ax[0, 0].bar(dept.index, dept.values, color=COLORS[:len(dept)])
    ax[0, 0].bar_label(bars, fmt="%.1f", padding=2)
    ax[0, 0].set(title="Average Marks by Department", ylabel="Average marks",
                 ylim=(0, max(dept.values) * 1.15))

    # 2 Histogram: distribution of Average
    ax[0, 1].hist(df["Average"], bins=20, color=COLORS[0], edgecolor="white")
    ax[0, 1].axvline(df["Average"].mean(), color=COLORS[3], ls="--",
                     label=f"Mean {df['Average'].mean():.1f}")
    ax[0, 1].axvline(40, color="black", ls=":", label="Pass mark 40")
    ax[0, 1].set(title="Distribution of Average Marks", xlabel="Average", ylabel="Students")
    ax[0, 1].legend()

    # 3 Scatter: study hours vs average (+ trend line)
    x, y = df["Study_Hours_Per_Week"], df["Average"]
    ax[0, 2].scatter(x, y, alpha=0.5, color=COLORS[2], s=18)
    m, b = np.polyfit(x, y, 1)
    xs = np.linspace(x.min(), x.max(), 50)
    ax[0, 2].plot(xs, m * xs + b, color=COLORS[3], label=f"r = {x.corr(y):.2f}")
    ax[0, 2].set(title="Study Hours vs Average", xlabel="Study hours per week", ylabel="Average")
    ax[0, 2].legend()

    # 4 Box: marks by subject
    ax[1, 0].boxplot([df[s] for s in SUBJECTS], tick_labels=SUBJECTS, patch_artist=True,
                     boxprops=dict(facecolor="#BFD7EA"), medianprops=dict(color="black"))
    ax[1, 0].set(title="Marks by Subject", ylabel="Marks")

    # 5 Pie: grade distribution
    g = df["Grade"].value_counts().reindex(GRADE_ORDER).dropna()
    wedges, _ = ax[1, 1].pie(g.values, startangle=90, colors=COLORS[:len(g)],
                             wedgeprops=dict(edgecolor="white"))
    ax[1, 1].legend(wedges, [f"{k}: {v} ({v / g.sum() * 100:.1f}%)" for k, v in g.items()],
                    loc="center left", bbox_to_anchor=(0.95, 0.5), frameon=False)
    ax[1, 1].set_title("Grade Distribution")

    # 6 Line: average marks by exam date
    by_date = df.groupby("Exam_Date")["Average"].mean().sort_index()
    ax[1, 2].plot(by_date.index, by_date.values, marker="o", color=COLORS[1])
    ax[1, 2].set(title="Average Marks by Exam Date", xlabel="Exam date", ylabel="Average")
    ax[1, 2].tick_params(axis="x", rotation=45)

    for a in (ax[0, 0], ax[0, 1], ax[0, 2], ax[1, 0], ax[1, 2]):
        a.grid(alpha=0.25)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"[charts] Saved {path}")


def outlier_boxplots(raw, clean, path="outliers_before_after.png"):
    """Box plots of the problem columns before and after cleaning."""
    cols = ["Study_Hours_Per_Week", "Statistics"]
    fig, ax = plt.subplots(1, 2, figsize=(10, 5))
    for a, c in zip(ax, cols):
        a.boxplot([raw[c].dropna(), clean[c]], tick_labels=["Before", "After"], patch_artist=True,
                  boxprops=dict(facecolor="#BFD7EA"), medianprops=dict(color="black"))
        a.set_title(c.replace("_", " "))
        a.grid(alpha=0.25)
    fig.suptitle("Outlier handling (IQR rule)")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    print(f"[charts] Saved {path}")
