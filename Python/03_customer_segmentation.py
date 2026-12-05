import pandas as pd
import numpy as np
from pathlib import Path

# ---------- Paths ----------
BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "Dataset" / "cleaned" / "European_Bank_Cleaned.csv"
OUTPUT_DIR = BASE_DIR / "Dataset" / "cleaned"
SEGMENT_DIR = BASE_DIR / "Reports" / "segment_tables"
SEGMENT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT_FILE)

# =====================================================
# PART 1: CREATE SEGMENTS
# =====================================================

# A. Age segment
df["AgeGroup"] = pd.cut(
    df["Age"],
    bins=[0, 29, 45, 60, 200],
    labels=["Young (<30)", "Adult (30-45)", "Middle-aged (46-60)", "Senior (>60)"],
)

# B. Credit score segment (quartile based)
q1, q3 = df["CreditScore"].quantile([0.25, 0.75])
df["CreditSegment"] = pd.cut(
    df["CreditScore"],
    bins=[0, q1, q3, 1000],
    labels=["Low", "Medium", "High"],
    include_lowest=True,
)

# C. Tenure segment
df["TenureSegment"] = pd.cut(
    df["Tenure"],
    bins=[-1, 2, 7, 10],
    labels=["New (0-2 yrs)", "Mid-term (3-7 yrs)", "Long-term (8-10 yrs)"],
)

# D. Balance segment (zero balance kept separate)
median_nonzero = df.loc[df["Balance"] > 0, "Balance"].median()
df["BalanceSegment"] = np.where(
    df["Balance"] == 0,
    "Zero Balance",
    np.where(df["Balance"] < median_nonzero, "Low Balance", "High Balance"),
)

# E. Activity status
df["ActivityStatus"] = df["IsActiveMember"].map({1: "Active", 0: "Inactive"})

# F. High-value customer
#    Rule: balance in top 25% of all customers AND salary at or above median
balance_p75 = df["Balance"].quantile(0.75)
salary_median = df["EstimatedSalary"].median()
df["HighValue"] = (
    (df["Balance"] >= balance_p75) & (df["EstimatedSalary"] >= salary_median)
).astype(int)

print("========== SEGMENT THRESHOLDS (write these in the report) ==========")
print(f"Credit score  : Low < {q1:.0f} | Medium {q1:.0f}-{q3:.0f} | High > {q3:.0f}")
print("Tenure        : New 0-2 | Mid-term 3-7 | Long-term 8-10 years")
print(f"Balance       : Zero = 0 | Low < {median_nonzero:,.2f} | High >= {median_nonzero:,.2f}")
print(f"High-value    : Balance >= {balance_p75:,.2f} AND Salary >= {salary_median:,.2f}")

# =====================================================
# PART 2: SEGMENT CHURN TABLES
# =====================================================
total = len(df)
churned = int(df["Exited"].sum())
overall_rate = churned / total * 100


def churn_table(data, column):
    t = (
        data.groupby(column, observed=True)["Exited"]
        .agg(Customers="count", Churned="sum", ChurnRate="mean")
        .reset_index()
    )
    t["ChurnRate"] = (t["ChurnRate"] * 100).round(2)
    t["VsOverall"] = (t["ChurnRate"] - overall_rate).round(2)
    return t


print("\n========== SEGMENT CHURN RATES ==========")
segment_columns = ["Geography", "Gender", "AgeGroup", "CreditSegment",
                   "TenureSegment", "BalanceSegment", "ActivityStatus"]

all_tables = []
for col in segment_columns:
    t = churn_table(df, col)
    print(f"\n--- {col} ---")
    print(t)
    t.to_csv(SEGMENT_DIR / f"churn_by_{col}.csv", index=False)
    temp = t.rename(columns={col: "Segment"})
    temp.insert(0, "SegmentType", col)
    all_tables.append(temp)

pd.concat(all_tables).to_csv(SEGMENT_DIR / "all_segment_churn_rates.csv", index=False)

# =====================================================
# PART 3: THE FIVE KPIs
# =====================================================
print("\n========== KPI RESULTS ==========")

# KPI 1: overall churn rate
print(f"\nKPI 1 - Overall Churn Rate: {overall_rate:.2f}%")

# KPI 2: segment churn rate (see tables above)
print("KPI 2 - Segment Churn Rate: see the segment tables above")

# KPI 3: high-value churn
hv = df[df["HighValue"] == 1]
hv_churned = int(hv["Exited"].sum())
hv_ratio = hv_churned / churned * 100
hv_rate = hv_churned / len(hv) * 100
print("\nKPI 3 - High-Value Churn")
print(f"  High-value customers         : {len(hv)}")
print(f"  High-value churned           : {hv_churned}")
print(f"  High-Value Churn Ratio       : {hv_ratio:.2f}%  (share of all churn)")
print(f"  Churn rate inside high-value : {hv_rate:.2f}%")

# KPI 4: geographic risk index
geo = churn_table(df, "Geography")
geo["GeographicRiskIndex"] = (geo["ChurnRate"] / overall_rate).round(2)
print("\nKPI 4 - Geographic Risk Index")
print(geo[["Geography", "ChurnRate", "GeographicRiskIndex"]])
geo.to_csv(SEGMENT_DIR / "geographic_risk_index.csv", index=False)

# KPI 5: engagement drop indicator
act = churn_table(df, "ActivityStatus").set_index("ActivityStatus")
gap = act.loc["Inactive", "ChurnRate"] - act.loc["Active", "ChurnRate"]
ratio = act.loc["Inactive", "ChurnRate"] / act.loc["Active", "ChurnRate"]
print("\nKPI 5 - Engagement Drop Indicator")
print(f"  Active churn rate   : {act.loc['Active', 'ChurnRate']:.2f}%")
print(f"  Inactive churn rate : {act.loc['Inactive', 'ChurnRate']:.2f}%")
print(f"  Gap                 : {gap:.2f} percentage points")
print(f"  Inactive / Active   : {ratio:.2f}x")
print("  (descriptive comparison only, not proof of cause)")

# =====================================================
# PART 4: HIGH-RISK COMBINED SEGMENTS
# =====================================================
print("\n========== HIGH-RISK COMBINED SEGMENTS (min 100 customers) ==========")

combos = [
    ["Geography", "ActivityStatus"],
    ["AgeGroup", "ActivityStatus"],
    ["Geography", "AgeGroup"],
    ["Geography", "Gender"],
]

combo_results = []
for cols in combos:
    t = (
        df.groupby(cols, observed=True)["Exited"]
        .agg(Customers="count", Churned="sum", ChurnRate="mean")
        .reset_index()
    )
    t["ChurnRate"] = (t["ChurnRate"] * 100).round(2)
    t["Segment"] = t[cols].astype(str).agg(" + ".join, axis=1)
    combo_results.append(t[["Segment", "Customers", "Churned", "ChurnRate"]])

combo_all = pd.concat(combo_results)
combo_all = combo_all[combo_all["Customers"] >= 100].sort_values("ChurnRate", ascending=False)
top10 = combo_all.head(10).reset_index(drop=True)
print(top10)
combo_all.to_csv(SEGMENT_DIR / "high_risk_combined_segments.csv", index=False)

# =====================================================
# PART 5: SAVE SEGMENTED DATASET
# =====================================================
for col in ["AgeGroup", "CreditSegment", "TenureSegment"]:
    df[col] = df[col].astype(str)

OUTPUT_FILE = OUTPUT_DIR / "European_Bank_Segmented.csv"
df.to_csv(OUTPUT_FILE, index=False)

print("\n========== SAVED ==========")
print("Segmented dataset :", OUTPUT_FILE)
print("Segment tables    :", SEGMENT_DIR)
print("Shape of segmented dataset:", df.shape)