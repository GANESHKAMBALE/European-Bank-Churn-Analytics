import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "Dataset" / "cleaned" / "European_Bank_Segmented.csv"
OUT_DIR = BASE_DIR / "Reports" / "segment_tables"
OUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT_FILE)
df["SalaryBand"] = pd.qcut(df["EstimatedSalary"], 4,
                           labels=["Low", "Lower-mid", "Upper-mid", "High"]).astype(str)

total = len(df)
churned_total = int(df["Exited"].sum())
retained = df[df["Exited"] == 0]
churned = df[df["Exited"] == 1]

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)
pd.set_option("display.float_format", lambda x: f"{x:,.2f}")

# =====================================================
# 1. CHURN CONTRIBUTION BY SEGMENT
# =====================================================
print("\n========== 1. CHURN CONTRIBUTION BY SEGMENT ==========")
print("PctOfCustomers = size of the segment | PctOfChurn = share of all churn it produces")
print("ChurnIndex = PctOfChurn / PctOfCustomers (above 1 = produces more churn than its size)\n")

segment_columns = ["Geography", "Gender", "AgeGroup", "CreditSegment",
                   "TenureSegment", "BalanceSegment", "ActivityStatus", "NumOfProducts"]
parts = []
for col in segment_columns:
    t = (df.groupby(col, observed=True)["Exited"]
           .agg(Customers="count", Churned="sum").reset_index()
           .rename(columns={col: "Segment"}))
    t.insert(0, "SegmentType", col)
    t["Segment"] = t["Segment"].astype(str)
    t["PctOfCustomers"] = t["Customers"] / total * 100
    t["PctOfChurn"] = t["Churned"] / churned_total * 100
    t["ChurnIndex"] = t["PctOfChurn"] / t["PctOfCustomers"]
    parts.append(t)
contribution = pd.concat(parts, ignore_index=True)
print(contribution.to_string(index=False))
contribution.to_csv(OUT_DIR / "churn_contribution_by_segment.csv", index=False)

# =====================================================
# 2. CHURNED VS RETAINED PROFILE
# =====================================================
print("\n========== 2. CHURNED VS RETAINED PROFILE ==========")
numeric = ["CreditScore", "Age", "Tenure", "Balance", "NumOfProducts", "EstimatedSalary"]
rows = []
for c in numeric:
    rows.append([f"Average {c}", retained[c].mean(), churned[c].mean()])

flags = {
    "% Active members": lambda d: (d["IsActiveMember"] == 1).mean() * 100,
    "% With credit card": lambda d: (d["HasCrCard"] == 1).mean() * 100,
    "% Female": lambda d: (d["Gender"] == "Female").mean() * 100,
    "% Germany": lambda d: (d["Geography"] == "Germany").mean() * 100,
    "% France": lambda d: (d["Geography"] == "France").mean() * 100,
    "% Spain": lambda d: (d["Geography"] == "Spain").mean() * 100,
    "% Zero balance": lambda d: (d["Balance"] == 0).mean() * 100,
    "% Aged 46-60": lambda d: (d["AgeGroup"] == "Middle-aged (46-60)").mean() * 100,
    "% High-value": lambda d: (d["HighValue"] == 1).mean() * 100,
}
for name, fn in flags.items():
    rows.append([name, fn(retained), fn(churned)])

profile = pd.DataFrame(rows, columns=["Measure", "Retained", "Churned"])
profile["Difference"] = profile["Churned"] - profile["Retained"]
print(profile.to_string(index=False))
profile.to_csv(OUT_DIR / "churned_vs_retained_profile.csv", index=False)

# =====================================================
# 3. REVENUE RISK (balance held by customers who left)
# =====================================================
print("\n========== 3. REVENUE RISK (balance held by churned customers) ==========")
total_balance = df["Balance"].sum()
churned_balance = churned["Balance"].sum()
print(f"Total balance held by all customers : {total_balance:,.0f}")
print(f"Balance held by churned customers   : {churned_balance:,.0f}")
print(f"Share of total balance lost         : {churned_balance / total_balance * 100:.2f}%")
print(f"Share of customers lost             : {churned_total / total * 100:.2f}%")
print(f"Average balance, churned customer   : {churned['Balance'].mean():,.0f}")
print(f"Average balance, retained customer  : {retained['Balance'].mean():,.0f}")

hv = df[df["HighValue"] == 1]
hv_lost = hv.loc[hv["Exited"] == 1, "Balance"].sum()
print(f"High-value churned balance          : {hv_lost:,.0f} "
      f"({hv_lost / churned_balance * 100:.2f}% of churned balance, "
      f"{hv_lost / total_balance * 100:.2f}% of total balance)")

risk_parts = []
for col in ["Geography", "AgeGroup", "ActivityStatus", "NumOfProducts"]:
    g = df.groupby(col, observed=True).apply(
        lambda x: pd.Series({
            "TotalBalance": x["Balance"].sum(),
            "BalanceOfChurned": x.loc[x["Exited"] == 1, "Balance"].sum(),
        }), include_groups=False).reset_index().rename(columns={col: "Segment"})
    g.insert(0, "SegmentType", col)
    g["Segment"] = g["Segment"].astype(str)
    g["PctOfSegmentBalanceLost"] = g["BalanceOfChurned"] / g["TotalBalance"] * 100
    g["PctOfAllChurnedBalance"] = g["BalanceOfChurned"] / churned_balance * 100
    risk_parts.append(g)
risk = pd.concat(risk_parts, ignore_index=True)
print()
print(risk.to_string(index=False))
risk.to_csv(OUT_DIR / "revenue_risk_by_segment.csv", index=False)

# =====================================================
# 4. SALARY VS BALANCE CHURN PATTERN
# =====================================================
print("\n========== 4. SALARY BAND x BALANCE SEGMENT (churn rate %) ==========")
order_sal = ["Low", "Lower-mid", "Upper-mid", "High"]
order_bal = ["Zero Balance", "Low Balance", "High Balance"]
rate = (df.pivot_table(index="SalaryBand", columns="BalanceSegment",
                       values="Exited", aggfunc="mean") * 100).reindex(index=order_sal, columns=order_bal)
count = df.pivot_table(index="SalaryBand", columns="BalanceSegment",
                       values="Exited", aggfunc="count").reindex(index=order_sal, columns=order_bal)
print("Churn rate (%):")
print(rate)
print("\nNumber of customers:")
print(count)
rate.to_csv(OUT_DIR / "salary_vs_balance_churn_rate.csv")

print("\nSalary band alone (churn rate %):")
print((df.groupby("SalaryBand")["Exited"].mean().reindex(order_sal) * 100))

print("\nSaved tables in:", OUT_DIR)