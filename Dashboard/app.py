import pandas as pd
import streamlit as st
from pathlib import Path

from charts import churn_table, bar_churn, pie_churn, age_histogram, country_map
from theme import CSS, CORAL, TEAL, GOLD, risk_color, kpi, card, hbar, paired, heat_cell, donut

st.set_page_config(page_title="European Bank Churn Analytics", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)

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


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&display=swap');

.dashboard-main-title {
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 28px !important;
    font-weight: 700 !important;
    line-height: 1.4 !important;
    letter-spacing: -0.8px;
    margin: 6px 0 5px 0;
    padding: 5px 0;
    color: #F8FAFC;
    overflow: visible;
}

.dashboard-main-title span {
    color: #2DD4BF;
}
</style>

<div class="dashboard-main-title">
    European Bank <span>/ Churn Intelligence</span>
</div>
""", unsafe_allow_html=True)

st.caption("Dataset: France, Germany and Spain, year 2025. Findings describe associations, not proven causes.")
st.caption("Dataset: France, Germany and Spain, year 2025. Findings describe associations, not proven causes.")

if df.empty:
    st.warning("No customers match the selected filters. Please widen the filters.")
    st.stop()

total = len(df)
churned = int(df["Exited"].sum())
retained = total - churned
rate = pct(churned, total)

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["Executive Overview", "Geography Analysis", "Age and Tenure", "High-Value Churn Explorer",
     "Drill-Down and Revenue Risk"]
)

# ---------------- Tab 1: Executive overview ----------------
ISO = {"FRA": "France", "DEU": "Germany", "ESP": "Spain"}
MID = "Middle-aged (46-60)"


def country_panel(data, country):
    sub = data if country == "All" else data[data["Geography"] == country]
    n = len(sub)
    ch = int(sub["Exited"].sum())
    r = pct(ch, n)
    lost = sub.loc[sub["Exited"] == 1, "Balance"].sum()
    mid = sub[sub["AgeGroup"] == MID]
    act = sub[sub["ActivityStatus"] == "Active"]
    ina = sub[sub["ActivityStatus"] == "Inactive"]
    ar, ir = pct(int(act["Exited"].sum()), len(act)), pct(int(ina["Exited"].sum()), len(ina))
    stats = [("Customers", f"{n:,}"), ("Churned", f"{ch:,}"), ("Risk index", f"{r / OVERALL_RATE:.2f}"),
             ("Age 46-60 churn", f"{pct(int(mid['Exited'].sum()), len(mid)):.2f}%"),
             ("Share of all churn", f"{pct(ch, churned):.2f}%"),
             ("Balance lost", f"{lost / 1e6:.1f}M ({pct(lost, sub['Balance'].sum()):.2f}%)")]
    tips = "".join(f'<div class="tip"><div class="s">{a}</div><b>{b}</b></div>' for a, b in stats)
    name = "All three countries" if country == "All" else country
    return (f'<div class="card"><div class="ks">Selected</div><div style="font-size:22px;font-weight:700">{name}</div>'
            f'<div class="kv" style="color:{risk_color(r, OVERALL_RATE)}">{r:.2f}% <span class="ks">churn rate</span></div>'
            f'<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:10px 0">{tips}</div>'
            + hbar("Active", ar, TEAL, f"{ar:.2f}%", 64, 1.6) + hbar("Inactive", ir, CORAL, f"{ir:.2f}%", 64, 1.6) + "</div>")


with tab1:
    seg = df[(df["AgeGroup"] == MID) & (df["ActivityStatus"] == "Inactive")]
    if churned:
        st.markdown(f'<div class="ins"><span class="tag">INSIGHT</span><span><b>Inactive customers aged 46-60</b> are '
                    f'{pct(len(seg), total):.1f}% of the selected customers but cause '
                    f'{pct(int(seg["Exited"].sum()), churned):.1f}% of the churn.</span></div>', unsafe_allow_html=True)

    total_bal = df["Balance"].sum()
    lost_bal = df.loc[df["Exited"] == 1, "Balance"].sum()
    lost_share = pct(lost_bal, total_bal)
    geo_t = churn_table(df, "Geography").sort_values("ChurnRate", ascending=False)
    top = geo_t.iloc[0]
    act_t = churn_table(df, "ActivityStatus").set_index("ActivityStatus")["ChurnRate"]
    ratio = act_t.get("Inactive", 0) / act_t["Active"] if act_t.get("Active", 0) else 0
    hv = df[df["HighValue"] == 1]
    kpis = [
        ("Overall churn", f"{rate:.2f}%", f"{churned:,} of {total:,} customers", "#E6EDF7"),
        ("Balance lost", f"{lost_share:.2f}%", f"{lost_bal / 1e6:.1f}M held by churned customers", CORAL),
        ("Highest-risk country", top["Geography"], f"{top['ChurnRate']:.2f}% churn, risk index {top['ChurnRate'] / OVERALL_RATE:.2f}", GOLD),
        ("Inactive vs active", f"{ratio:.2f}x", f"{act_t.get('Inactive', 0):.2f}% vs {act_t.get('Active', 0):.2f}% churn", "#E6EDF7"),
        ("High-value churn ratio", f"{pct(int(hv['Exited'].sum()), churned):.2f}%",
         f"{pct(int(hv['Exited'].sum()), len(hv)):.2f}% churn inside the group", "#E6EDF7"),
    ]
    for i, (col, k) in enumerate(zip(st.columns(5), kpis)):
        col.markdown(kpi(k[0], k[1], k[2], k[3], i), unsafe_allow_html=True)
    st.write("")

    r1, r2, r3 = st.columns([1.05, 0.85, 1.4])
    hm = ('<div class="hm"><div class="l"></div><div class="l" style="text-align:center">Active</div>'
          '<div class="l" style="text-align:center">Inactive</div>')
    for ag in AGE_ORDER:
        hm += '<div class="l">' + ag.replace("<", "&lt;").replace(">", "&gt;") + '</div>'
        for st_name in ("Active", "Inactive"):
            cell = df[(df["AgeGroup"] == ag) & (df["ActivityStatus"] == st_name)]
            hm += heat_cell(pct(int(cell["Exited"].sum()), len(cell)), len(cell))
    r1.markdown(card("Risk matrix: churn rate by age and activity", hm + "</div>"), unsafe_allow_html=True)
    r2.markdown(card("Revenue at risk", donut(lost_share, f"of the balance held by the selected customers left with churned customers ({lost_bal / 1e6:.1f}M)"), 1), unsafe_allow_html=True)
    with r3:
        st.markdown('<div class="ct">Country map: click a country</div>', unsafe_allow_html=True)
        ver = st.session_state.get("map_ver", 0)
        fig = country_map(churn_table(df, "Geography"))
        pts = []
        if fig is not None:
            try:
                ev = st.plotly_chart(fig, on_select="rerun", selection_mode="points", key=f"map{ver}")
            except TypeError:
                ev = None
                st.plotly_chart(fig)
            try:
                pts = ev["selection"]["points"]
            except Exception:
                pts = []
        else:
            st.info("Install plotly to see the map: pip install plotly")
        choice = st.radio("Country", ["All", "France", "Germany", "Spain"], horizontal=True, label_visibility="collapsed")
        country = ISO.get(pts[0].get("location"), choice) if pts else choice
        if pts and st.button("Reset map selection"):
            st.session_state["map_ver"] = ver + 1
            st.rerun()
        st.markdown(country_panel(df, country), unsafe_allow_html=True)

    q1, q2, q3 = st.columns(3)
    age_t = churn_table(df, "AgeGroup").set_index("AgeGroup").reindex(AGE_ORDER).dropna().reset_index()
    rows = "".join(hbar(r["AgeGroup"].split(" (")[0], r["ChurnRate"], risk_color(r["ChurnRate"], OVERALL_RATE), None, 96, 1.6)
                   for _, r in age_t.iterrows())
    q1.markdown(card(f"Churn by age group (average {OVERALL_RATE:.2f}%)", rows), unsafe_allow_html=True)

    groups = [("Germany", df["Geography"] == "Germany"), ("Age 46-60", df["AgeGroup"] == MID),
              ("Inactive", df["ActivityStatus"] == "Inactive"), ("1 product", df["NumOfProducts"] == 1)]
    prs = "".join(paired(n, pct(int(m.sum()), total), pct(int(df.loc[m, "Exited"].sum()), churned)) for n, m in groups)
    q2.markdown(card("Share of customers vs share of churn", prs + '<div class="ks">Blue = % of customers, red = % of churn</div>', 1), unsafe_allow_html=True)

    combos = []
    for c1_, c2_ in [("AgeGroup", "ActivityStatus"), ("Geography", "AgeGroup"), ("Geography", "ActivityStatus")]:
        g = df.groupby([c1_, c2_], observed=True)["Exited"].agg(n="count", ch="sum").reset_index()
        for _, rw in g[g["n"] >= 100].iterrows():
            combos.append((f"{rw[c1_]} + {rw[c2_]}".replace(" (46-60)", "").replace(" (30-45)", "").replace(" (<30)", "").replace(" (>60)", ""), pct(rw["ch"], rw["n"]), int(rw["n"])))
    combos = sorted(combos, key=lambda x: -x[1])[:4]
    top_rows = "".join(hbar(n, v, risk_color(v, OVERALL_RATE), f"{v:.1f}%", 150, 1.2) for n, v, _ in combos)
    q3.markdown(card("Highest-risk segments (groups of 100+)", top_rows or '<div class="ks">No groups of 100+ customers</div>', 2), unsafe_allow_html=True)

    with st.expander("More overview charts"):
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