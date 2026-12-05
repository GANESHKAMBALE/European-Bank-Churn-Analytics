import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")  # charts are saved as files, no pop-up windows
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# ---------- Paths ----------
BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "Dataset" / "cleaned" / "European_Bank_Cleaned.csv"
CHART_DIR = BASE_DIR / "Reports" / "eda_charts"
CHART_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT_FILE)
sns.set_theme(style="whitegrid")

# ---------- Helper functions ----------
def churn_table(data, column):
    """Customers, churned count and churn rate for each value of a column."""
    t = (
        data.groupby(column, observed=True)["Exited"]
        .agg(Customers="count", Churned="sum", ChurnRate="mean")
        .reset_index()
    )
    t["ChurnRate"] = (t["ChurnRate"] * 100).round(2)
    return t


def bar_chart(table, column, title, filename):
    plt.figure(figsize=(7, 4))
    ax = sns.barplot(data=table, x=column, y="ChurnRate", color="#3b6ea5")
    ax.axhline(overall_rate, color="red", linestyle="--", label=f"Overall {overall_rate:.2f}%")
    for p in ax.patches:
        ax.annotate(f"{p.get_height():.1f}%", (p.get_x() + p.get_width() / 2, p.get_height()),
                    ha="center", va="bottom", fontsize=9)
    plt.title(title)
    plt.ylabel("Churn Rate (%)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(CHART_DIR / filename, dpi=150)
    plt.close()


# ---------- 1. Overall churn ----------
total = len(df)
churned = int(df["Exited"].sum())
overall_rate = churned / total * 100

print("\n========== 1. OVERALL CHURN ==========")
print(f"Total customers : {total}")
print(f"Retained        : {total - churned}")
print(f"Churned         : {churned}")
print(f"Churn rate      : {overall_rate:.2f}%")

plt.figure(figsize=(5, 4))
plt.pie([total - churned, churned], labels=["Retained", "Churned"], autopct="%1.1f%%",
        colors=["#4c9f70", "#d9534f"], startangle=90)
plt.title("Retained vs Churned Customers")
plt.tight_layout()
plt.savefig(CHART_DIR / "01_overall_churn.png", dpi=150)
plt.close()

# ---------- 2. Geography ----------
geo = churn_table(df, "Geography")
geo["GeographicRiskIndex"] = (geo["ChurnRate"] / overall_rate).round(2)
print("\n========== 2. GEOGRAPHY ==========")
print(geo)
bar_chart(geo, "Geography", "Churn Rate by Country", "02_churn_by_geography.png")

# ---------- 3. Gender ----------
gender = churn_table(df, "Gender")
print("\n========== 3. GENDER ==========")
print(gender)
bar_chart(gender, "Gender", "Churn Rate by Gender", "03_churn_by_gender.png")

# ---------- 4. Age group ----------
df["AgeGroup"] = pd.cut(
    df["Age"], bins=[0, 29, 45, 60, 200],
    labels=["Young (<30)", "Adult (30-45)", "Middle-aged (46-60)", "Senior (>60)"],
)
age = churn_table(df, "AgeGroup")
print("\n========== 4. AGE GROUP ==========")
print(age)
bar_chart(age, "AgeGroup", "Churn Rate by Age Group", "04_churn_by_age_group.png")

# ---------- 5. Tenure ----------
tenure = churn_table(df, "Tenure")
print("\n========== 5. TENURE (years) ==========")
print(tenure)
bar_chart(tenure, "Tenure", "Churn Rate by Tenure", "05_churn_by_tenure.png")

# ---------- 6. Credit score ----------
q1, q3 = df["CreditScore"].quantile([0.25, 0.75])
df["CreditSegment"] = pd.cut(
    df["CreditScore"], bins=[0, q1, q3, 1000],
    labels=["Low", "Medium", "High"], include_lowest=True,
)
print("\n========== 6. CREDIT SCORE ==========")
print(f"Quartile cut-offs used: Q1 = {q1:.0f}, Q3 = {q3:.0f}")
credit = churn_table(df, "CreditSegment")
print(credit)
bar_chart(credit, "CreditSegment", "Churn Rate by Credit Score Segment", "06_churn_by_credit.png")

# ---------- 7. Balance ----------
median_nonzero = df.loc[df["Balance"] > 0, "Balance"].median()
df["BalanceSegment"] = np.where(
    df["Balance"] == 0, "Zero Balance",
    np.where(df["Balance"] < median_nonzero, "Low Balance", "High Balance"),
)
print("\n========== 7. BALANCE ==========")
print(f"Median of non-zero balances: {median_nonzero:,.2f}")
balance = churn_table(df, "BalanceSegment")
print(balance)
bar_chart(balance, "BalanceSegment", "Churn Rate by Balance Segment", "07_churn_by_balance.png")

# ---------- 8. Activity ----------
df["Activity"] = df["IsActiveMember"].map({1: "Active", 0: "Inactive"})
activity = churn_table(df, "Activity")
print("\n========== 8. CUSTOMER ACTIVITY ==========")
print(activity)
bar_chart(activity, "Activity", "Churn Rate: Active vs Inactive", "08_churn_by_activity.png")

# ---------- 9. Number of products ----------
products = churn_table(df, "NumOfProducts")
print("\n========== 9. NUMBER OF PRODUCTS ==========")
print(products)
print("Note: 3 and 4 product groups are small, so read them carefully.")
bar_chart(products, "NumOfProducts", "Churn Rate by Number of Products", "09_churn_by_products.png")

# ---------- 10. Credit card ----------
card = churn_table(df.assign(CreditCard=df["HasCrCard"].map({1: "Has Card", 0: "No Card"})), "CreditCard")
print("\n========== 10. CREDIT CARD ==========")
print(card)

# ---------- 11. Age distribution ----------
plt.figure(figsize=(7, 4))
sns.histplot(data=df, x="Age", hue="Exited", bins=30, multiple="stack",
             palette={0: "#4c9f70", 1: "#d9534f"})
plt.title("Age Distribution (0 = Stayed, 1 = Churned)")
plt.tight_layout()
plt.savefig(CHART_DIR / "11_age_distribution.png", dpi=150)
plt.close()

# ---------- 12. Correlation with churn ----------
num_cols = ["CreditScore", "Age", "Tenure", "Balance", "NumOfProducts",
            "HasCrCard", "IsActiveMember", "EstimatedSalary", "Exited"]
corr = df[num_cols].corr()
print("\n========== 12. CORRELATION WITH EXITED ==========")
print(corr["Exited"].drop("Exited").sort_values(key=abs, ascending=False).round(3))

plt.figure(figsize=(8, 6))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0)
plt.title("Correlation Heatmap")
plt.tight_layout()
plt.savefig(CHART_DIR / "12_correlation_heatmap.png", dpi=150)
plt.close()

# ---------- 13. Churned customers: balance and salary ----------
print("\n========== 13. AVERAGE VALUES: STAYED vs CHURNED ==========")
print(df.groupby("Exited")[["CreditScore", "Age", "Balance", "EstimatedSalary"]].mean().round(2))

print(f"\nDone. Charts saved in: {CHART_DIR}")
