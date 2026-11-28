"""
Internship Program Analysis
Step 1: Collect data (sample dataset generated here - replace with your real CSV)
Step 2: Identify trends by department, duration, mentor interaction
Step 3: Visualize with Matplotlib
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

OUT = Path(__file__).parent
rng = np.random.default_rng(42)

# ---------- STEP 1: COLLECT DATA ----------
# SAMPLE DATA ONLY. To use real data, skip this block and do:
#   df = pd.read_csv("internship_data.csv")
n = 300
departments = ["Web Development", "Cloud Computing", "Digital Marketing", "Data Analysis", "Graphic Design"]
dept_base = {"Web Development": 0.70, "Cloud Computing": 0.58, "Digital Marketing": 0.74,
             "Data Analysis": 0.64, "Graphic Design": 0.78}
df = pd.DataFrame({
    "intern_id": [f"INT{i:03d}" for i in range(1, n + 1)],
    "department": rng.choice(departments, n, p=[0.28, 0.2, 0.2, 0.17, 0.15]),
    "duration_weeks": rng.choice([4, 6, 8, 12], n, p=[0.25, 0.3, 0.3, 0.15]),
})
# mentor sessions per week (0 to 4), more likely 1-2
df["mentor_sessions_per_week"] = np.clip(rng.poisson(1.8, n), 0, 4)

# completion chance depends on department, duration, mentor contact
p = df["department"].map(dept_base)
p = p - (df["duration_weeks"] - 4) * 0.012
p = p + (df["mentor_sessions_per_week"] - 1.8) * 0.12
p = p.clip(0.05, 0.97)
df["completed"] = rng.random(n) < p
df["status"] = np.where(df["completed"], "Completed", "Dropped out")
# dropouts leave at some week before the end
df["dropout_week"] = np.where(
    df["completed"], np.nan,
    np.maximum(1, (df["duration_weeks"] * rng.uniform(0.1, 0.8, n)).round())
)
df["enrolled"] = 1
df.drop(columns="completed").to_csv(OUT / "internship_data.csv", index=False)

# ---------- STEP 2: IDENTIFY TRENDS ----------
df["completed"] = (df["status"] == "Completed").astype(int)
df["mentor_level"] = pd.cut(df["mentor_sessions_per_week"], bins=[-1, 0, 1, 2, 4],
                            labels=["None (0)", "Low (1)", "Medium (2)", "High (3-4)"])

def rate_table(col):
    t = df.groupby(col, observed=True).agg(enrolled=("enrolled", "sum"),
                                           completed=("completed", "sum"))
    t["dropped"] = t["enrolled"] - t["completed"]
    t["completion_rate_%"] = (t["completed"] / t["enrolled"] * 100).round(1)
    return t

overall = df["completed"].mean() * 100
by_dept = rate_table("department").sort_values("completion_rate_%", ascending=False)
by_dur = rate_table("duration_weeks")
by_mentor = rate_table("mentor_level")

print(f"Enrolled: {len(df)} | Completed: {df['completed'].sum()} | "
      f"Dropped: {len(df) - df['completed'].sum()} | Completion rate: {overall:.1f}%\n")
for name, t in [("DEPARTMENT", by_dept), ("DURATION (weeks)", by_dur), ("MENTOR INTERACTION", by_mentor)]:
    print(f"--- {name} ---\n{t}\n")

# correlation of mentor contact with completion
corr = df["mentor_sessions_per_week"].corr(df["completed"])
print(f"Correlation (mentor sessions vs completion): {corr:.2f}")

# ---------- STEP 3: VISUALIZE ----------
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
BLUE, RED, GREY = "#2E75B6", "#C0504D", "#7F7F7F"

def bar_rate(ax, t, title, xlabel, rotate=0):
    bars = ax.bar(t.index.astype(str), t["completion_rate_%"], color=BLUE)
    ax.axhline(overall, color=GREY, ls="--", lw=1, label=f"Overall {overall:.0f}%")
    ax.set_ylim(0, 100); ax.set_ylabel("Completion rate (%)")
    ax.set_title(title, fontweight="bold"); ax.set_xlabel(xlabel)
    for b, v in zip(bars, t["completion_rate_%"]):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.0f}%", ha="center", fontsize=9)
    ax.legend(frameon=False, loc="lower right")
    plt.setp(ax.get_xticklabels(), rotation=rotate, ha="right" if rotate else "center")

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("Internship Program Analysis - Completion Dashboard (sample data)",
             fontsize=15, fontweight="bold")

# 1) Enrollment vs completion vs dropouts by department
ax = axes[0, 0]
d = by_dept.sort_values("enrolled", ascending=False)
x = np.arange(len(d)); w = 0.27
ax.bar(x - w, d["enrolled"], w, label="Enrolled", color=GREY)
ax.bar(x, d["completed"], w, label="Completed", color=BLUE)
ax.bar(x + w, d["dropped"], w, label="Dropped out", color=RED)
ax.set_xticks(x); ax.set_xticklabels(d.index, rotation=20, ha="right")
ax.set_title("Enrollment, Completion & Dropouts by Department", fontweight="bold")
ax.set_ylabel("Interns"); ax.legend(frameon=False)

# 2) Completion rate by department
bar_rate(axes[0, 1], by_dept, "Completion Rate by Department", "", rotate=20)
# 3) by duration
bar_rate(axes[1, 0], by_dur, "Completion Rate by Duration", "Internship length (weeks)")
# 4) by mentor interaction
bar_rate(axes[1, 1], by_mentor, "Completion Rate by Mentor Interaction", "Mentor sessions per week")

plt.tight_layout(rect=[0, 0, 1, 0.96])
plt.savefig(OUT / "dashboard.png", dpi=150)

# extra: when do dropouts happen? (share of dropouts by week)
fig2, ax2 = plt.subplots(figsize=(8, 4.5))
dw = df.dropna(subset=["dropout_week"])["dropout_week"].astype(int).value_counts().sort_index()
ax2.bar(dw.index, dw.values, color=RED)
ax2.set_title("When Do Interns Drop Out?", fontweight="bold")
ax2.set_xlabel("Week of dropout"); ax2.set_ylabel("Number of interns")
plt.tight_layout(); plt.savefig(OUT / "dropout_timing.png", dpi=150)

print("\nEarly dropouts (weeks 1-3) share:",
      f"{dw[dw.index <= 3].sum() / dw.sum() * 100:.0f}%")
