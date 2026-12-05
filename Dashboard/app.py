import pandas as pd
import streamlit as st
from pathlib import Path

from charts import churn_table, bar_churn, pie_churn, age_histogram

st.set_page_config(page_title="European Bank Churn Analytics", layout="wide")

DATA_FILE = (Path(__file__).resolve().parent.parent
             / "Dataset" / "cleaned" / "European_Bank_Segmented.csv")

AGE_ORDER = ["Young (<30)", "Adult (30-45)", "Middle-aged (46-60)", "Senior (>60)"]
CREDIT_ORDER = ["Low", "Medium", "High"]
TENURE_ORDER = ["New (0-2 yrs)", "Mid-term (3-7 yrs)", "Long-term (8-10 yrs)"]
BALANCE_ORDER = ["Zero Balance", "Low Balance", "High Balance"]
SALARY_ORDER = ["Low", "Lower-mid", "Upper-mid", "High"]


@st.cache_data
def load_data():
    df = pd.read_csv(DATA_FILE)
    df["SalaryBand"] = pd.qcut(df["EstimatedSalary"], 4, labels=SALARY_ORDER).astype(str)
    return df


def pct(part, whole):
    return part / whole * 100 if whole else 0.0


if not DATA_FILE.exists():
    st.error(f"Data file not found: {DATA_FILE}. Run Python/03_customer_segmentation.py first.")
    st.stop()

full = load_data()
OVERALL_RATE = full["Exited"].mean() * 100  # fixed benchmark: all 10,000 customers

# ---------------- Sidebar filters ----------------
st.sidebar.header("Filters")


def pick(label, column, order=None):
    options = order if order else sorted(full[column].unique())
    return st.sidebar.multiselect(label, options, default=options)


geo_f = pick("Country", "Geography")
gender_f = pick("Gender", "Gender")
age_f = pick("Age Group", "AgeGroup", AGE_ORDER)
credit_f = pick("Credit Score", "CreditSegment", CREDIT_ORDER)
tenure_f = pick("Tenure", "TenureSegment", TENURE_ORDER)
balance_f = pick("Account Balance", "BalanceSegment", BALANCE_ORDER)
activity_f = pick("Customer Activity", "ActivityStatus", ["Active", "Inactive"])
status_f = st.sidebar.radio("Churn Status", ["All", "Churned only", "Retained only"])

df = full[
    full["Geography"].isin(geo_f)
    & full["Gender"].isin(gender_f)
    & full["AgeGroup"].isin(age_f)
    & full["CreditSegment"].isin(credit_f)
    & full["TenureSegment"].isin(tenure_f)
    & full["BalanceSegment"].isin(balance_f)
    & full["ActivityStatus"].isin(activity_f)
]
if status_f == "Churned only":
    df = df[df["Exited"] == 1]
elif status_f == "Retained only":
    df = df[df["Exited"] == 0]

st.sidebar.caption(f"{len(df):,} of {len(full):,} customers selected")

st.title("European Bank: Customer Segmentation & Churn Analytics")
st.caption("Dataset: France, Germany and Spain, year 2025. Findings describe associations, not proven causes.")

if df.empty:
    st.warning("No customers match the selected filters. Please widen the filters.")
    st.stop()

total = len(df)
churned = int(df["Exited"].sum())
retained = total - churned
rate = pct(churned, total)

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["Overall Summary", "Geography Analysis", "Age and Tenure", "High-Value Churn Explorer",
     "Drill-Down and Revenue Risk"]
)

# ---------------- Tab 1: Overall ----------------
with tab1:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Customers", f"{total:,}")
    c2.metric("Retained", f"{retained:,}")
    c3.metric("Churned", f"{churned:,}")
    c4.metric("Churn Rate", f"{rate:.2f}%", delta=f"{rate - OVERALL_RATE:+.2f} pts vs all customers",
              delta_color="inverse")

    left, right = st.columns(2)
    with left:
        st.pyplot(pie_churn(df))
    with right:
        st.subheader("Customers by Country")
        st.bar_chart(df["Geography"].value_counts())
        st.subheader("Churn Rate by Gender")
        st.pyplot(bar_churn(churn_table(df, "Gender"), "Gender", "Churn Rate by Gender", OVERALL_RATE))

    st.subheader("Churn by Customer Activity and Number of Products")
    a, b = st.columns(2)
    with a:
        st.pyplot(bar_churn(churn_table(df, "ActivityStatus"), "ActivityStatus",
                            "Active vs Inactive", OVERALL_RATE))
    with b:
        st.pyplot(bar_churn(churn_table(df, "NumOfProducts"), "NumOfProducts",
                            "By Number of Products", OVERALL_RATE))
        st.caption("Groups with 3 and 4 products are small, so read them carefully.")

# ---------------- Tab 2: Geography ----------------
with tab2:
    geo = churn_table(df, "Geography")
    geo["GeographicRiskIndex"] = (geo["ChurnRate"] / OVERALL_RATE).round(2)
    st.subheader("Country Comparison")
    st.caption(f"Geographic Risk Index = country churn rate / overall churn rate of all customers ({OVERALL_RATE:.2f}%). "
               "Above 1 means higher than average.")
    g1, g2 = st.columns(2)
    with g1:
        st.dataframe(geo, hide_index=True)
        st.pyplot(bar_churn(geo, "Geography", "Churn Rate by Country", OVERALL_RATE))
    with g2:
        st.subheader("Customers by Country")
        st.bar_chart(geo.set_index("Geography")["Customers"])
        st.subheader("Churn Rate: Country and Activity")
        pivot = (df.pivot_table(index="Geography", columns="ActivityStatus",
                                values="Exited", aggfunc="mean") * 100).round(2)
        st.dataframe(pivot)

# ---------------- Tab 3: Age and Tenure ----------------
with tab3:
    t1, t2 = st.columns(2)
    with t1:
        age_t = churn_table(df, "AgeGroup")
        age_t["AgeGroup"] = pd.Categorical(age_t["AgeGroup"], AGE_ORDER, ordered=True)
        st.pyplot(bar_churn(age_t.sort_values("AgeGroup"), "AgeGroup", "Churn Rate by Age Group", OVERALL_RATE))
    with t2:
        st.pyplot(age_histogram(df))

    t3, t4 = st.columns(2)
    with t3:
        ten_t = churn_table(df, "TenureSegment")
        ten_t["TenureSegment"] = pd.Categorical(ten_t["TenureSegment"], TENURE_ORDER, ordered=True)
        st.pyplot(bar_churn(ten_t.sort_values("TenureSegment"), "TenureSegment",
                            "Churn Rate by Tenure Segment", OVERALL_RATE))
    with t4:
        st.pyplot(bar_churn(churn_table(df, "Tenure"), "Tenure", "Churn Rate by Tenure (years)", OVERALL_RATE))

    st.subheader("New vs Long-term Customers")
    n1, n2 = st.columns(2)
    for col, seg in zip((n1, n2), ("New (0-2 yrs)", "Long-term (8-10 yrs)")):
        sub = df[df["TenureSegment"] == seg]
        col.metric(f"{seg}: churn rate", f"{pct(int(sub['Exited'].sum()), len(sub)):.2f}%",
                   delta=f"{len(sub):,} customers", delta_color="off")

# ---------------- Tab 4: High-Value ----------------
with tab4:
    hv = df[df["HighValue"] == 1]
    hv_churned = int(hv["Exited"].sum())
    st.caption("High-value customer = balance in the top 25% of all customers AND estimated salary at or above the median.")
    h1, h2, h3, h4 = st.columns(4)
    h1.metric("High-Value Customers", f"{len(hv):,}")
    h2.metric("High-Value Churned", f"{hv_churned:,}")
    h3.metric("High-Value Churn Ratio", f"{pct(hv_churned, churned):.2f}%",
              help="Share of all churned customers (in the current selection) who are high-value.")
    h4.metric("Churn Rate inside High-Value", f"{pct(hv_churned, len(hv)):.2f}%")

    v1, v2 = st.columns(2)
    with v1:
        bal_t = churn_table(df, "BalanceSegment")
        bal_t["BalanceSegment"] = pd.Categorical(bal_t["BalanceSegment"], BALANCE_ORDER, ordered=True)
        st.pyplot(bar_churn(bal_t.sort_values("BalanceSegment"), "BalanceSegment",
                            "Churn Rate by Balance Segment", OVERALL_RATE))
    with v2:
        sal_t = churn_table(df, "SalaryBand")
        sal_t["SalaryBand"] = pd.Categorical(sal_t["SalaryBand"], SALARY_ORDER, ordered=True)
        st.pyplot(bar_churn(sal_t.sort_values("SalaryBand"), "SalaryBand",
                            "Churn Rate by Salary Band (quartiles)", OVERALL_RATE))

    st.subheader("Salary Band vs Balance Segment (churn rate %)")
    st.caption("Shows whether churn follows salary, balance, or both. Salary bands are quartiles of all customers.")
    sb = (df.pivot_table(index="SalaryBand", columns="BalanceSegment",
                         values="Exited", aggfunc="mean") * 100).round(2)
    sb = sb.reindex(index=[x for x in SALARY_ORDER if x in sb.index],
                    columns=[x for x in BALANCE_ORDER if x in sb.columns])
    st.dataframe(sb)

    st.subheader("High-Value Customers Who Churned")
    cols = ["CustomerId", "Geography", "Gender", "Age", "Tenure", "Balance",
            "EstimatedSalary", "NumOfProducts", "ActivityStatus", "CreditScore"]
    details = hv[hv["Exited"] == 1][cols].sort_values("Balance", ascending=False)
    st.write(f"{len(details):,} customers")
    st.dataframe(details, hide_index=True)
    st.download_button("Download this table (CSV)", details.to_csv(index=False).encode("utf-8"),
                       file_name="high_value_churned_customers.csv", mime="text/csv")


# ---------------- Tab 5: Drill-down and revenue risk ----------------
DIMENSIONS = {
    "Country": "Geography",
    "Gender": "Gender",
    "Age group": "AgeGroup",
    "Credit score": "CreditSegment",
    "Tenure": "TenureSegment",
    "Balance": "BalanceSegment",
    "Customer activity": "ActivityStatus",
    "Number of products": "NumOfProducts",
}
FULL_LOST_SHARE = pct(full.loc[full["Exited"] == 1, "Balance"].sum(), full["Balance"].sum())

with tab5:
    st.subheader("Revenue Risk: Balance Held by Customers Who Left")
    st.caption("Balance is used as a measure of revenue at risk. The currency is not stated in the dataset.")
    total_bal = df["Balance"].sum()
    lost_bal = df.loc[df["Exited"] == 1, "Balance"].sum()
    lost_share = pct(lost_bal, total_bal)
    r1, r2, r3 = st.columns(3)
    r1.metric("Total balance (selection)", f"{total_bal:,.0f}")
    r2.metric("Balance held by churned customers", f"{lost_bal:,.0f}")
    r3.metric("Share of balance lost", f"{lost_share:.2f}%",
              delta=f"{lost_share - FULL_LOST_SHARE:+.2f} pts vs all customers", delta_color="inverse")

    st.subheader("Churn Contribution by Segment")
    st.caption("% of customers = size of the group. % of churn = share of all churn the group produces. "
               "Churn index above 1 means the group produces more churn than its size.")
    dim_name = st.selectbox("Segment type", list(DIMENSIONS.keys()), key="contrib_dim")
    dim_col = DIMENSIONS[dim_name]
    contrib = (df.groupby(dim_col, observed=True)["Exited"]
                 .agg(Customers="count", Churned="sum").reset_index()
                 .rename(columns={dim_col: "Segment"}))
    contrib["Segment"] = contrib["Segment"].astype(str)
    contrib["Churn rate %"] = (contrib["Churned"] / contrib["Customers"] * 100).round(2)
    contrib["% of customers"] = (contrib["Customers"] / total * 100).round(2)
    contrib["% of churn"] = (contrib["Churned"] / churned * 100).round(2) if churned else 0.0
    contrib["Churn index"] = (contrib["% of churn"] / contrib["% of customers"]).round(2)
    bal_lost = (df[df["Exited"] == 1].groupby(dim_col, observed=True)["Balance"].sum()
                  .rename("Balance of churned").reset_index().rename(columns={dim_col: "Segment"}))
    bal_lost["Segment"] = bal_lost["Segment"].astype(str)
    contrib = contrib.merge(bal_lost, on="Segment", how="left").fillna({"Balance of churned": 0})
    contrib["Balance of churned"] = contrib["Balance of churned"].round(0)
    st.dataframe(contrib, hide_index=True)

    st.subheader("Drill-Down: Customer List for One Segment")
    d1, d2 = st.columns(2)
    drill_name = d1.selectbox("Drill into", list(DIMENSIONS.keys()), key="drill_dim")
    drill_col = DIMENSIONS[drill_name]
    drill_values = sorted(df[drill_col].astype(str).unique())
    drill_value = d2.selectbox("Segment value", drill_values, key="drill_val")
    sub = df[df[drill_col].astype(str) == drill_value]
    sub_churned = int(sub["Exited"].sum())
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Customers in segment", f"{len(sub):,}")
    k2.metric("Churned", f"{sub_churned:,}")
    k3.metric("Churn rate", f"{pct(sub_churned, len(sub)):.2f}%")
    k4.metric("Balance of churned", f"{sub.loc[sub['Exited'] == 1, 'Balance'].sum():,.0f}")
    list_cols = ["CustomerId", "Geography", "Gender", "Age", "Tenure", "Balance", "EstimatedSalary",
                 "NumOfProducts", "ActivityStatus", "CreditScore", "Exited"]
    sub_table = sub[list_cols].sort_values("Balance", ascending=False)
    st.write(f"Showing the first 500 of {len(sub_table):,} customers (sorted by balance). The download has all of them.")
    st.dataframe(sub_table.head(500), hide_index=True)
    st.download_button("Download this segment (CSV)", sub_table.to_csv(index=False).encode("utf-8"),
                       file_name=f"segment_{drill_col}_{drill_value}.csv".replace(" ", "_"), mime="text/csv")

    st.subheader("Churned vs Retained Customer Profile")
    st.caption("Uses the current filters.")
    ret = df[df["Exited"] == 0]
    chn = df[df["Exited"] == 1]
    profile_rows = [
        ("Average age", ret["Age"].mean(), chn["Age"].mean()),
        ("Average credit score", ret["CreditScore"].mean(), chn["CreditScore"].mean()),
        ("Average tenure (years)", ret["Tenure"].mean(), chn["Tenure"].mean()),
        ("Average balance", ret["Balance"].mean(), chn["Balance"].mean()),
        ("Average estimated salary", ret["EstimatedSalary"].mean(), chn["EstimatedSalary"].mean()),
        ("Average number of products", ret["NumOfProducts"].mean(), chn["NumOfProducts"].mean()),
        ("% active members", (ret["IsActiveMember"] == 1).mean() * 100, (chn["IsActiveMember"] == 1).mean() * 100),
        ("% female", (ret["Gender"] == "Female").mean() * 100, (chn["Gender"] == "Female").mean() * 100),
        ("% Germany", (ret["Geography"] == "Germany").mean() * 100, (chn["Geography"] == "Germany").mean() * 100),
        ("% zero balance", (ret["Balance"] == 0).mean() * 100, (chn["Balance"] == 0).mean() * 100),
    ]
    prof = pd.DataFrame(profile_rows, columns=["Measure", "Retained", "Churned"])
    prof["Difference"] = prof["Churned"] - prof["Retained"]
    prof = prof.round(2)
    st.dataframe(prof, hide_index=True)