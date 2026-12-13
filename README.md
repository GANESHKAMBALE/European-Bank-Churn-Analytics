# Customer Segmentation & Churn Pattern Analytics in European Banking

A finance analytics project built for the Unified Mentor Data Analytics Internship. It analyses 10,000 retail bank customers from France, Germany and Spain (year 2025), finds which customer groups are leaving, measures the revenue at risk, and presents the results in an interactive Streamlit dashboard.

**Live dashboard:** `<https://european-bank-churn-1499.streamlit.app/>`
**Research paper:** `Reports/Research_Paper.docx` (PDF copy in `Reports/`)
**Executive summary:** `Reports/Executive_Summary.docx`

---

## Key results

| Result | Value |
|---|---|
| Overall churn rate | **20.37%** (2,037 of 10,000 customers) |
| Highest-risk country | **Germany 32.44%** (Geographic Risk Index 1.59); France 16.15%, Spain 16.67% |
| Highest-risk age group | **46-60: 51.12%** (16.5% of customers, 41.3% of all churn) |
| Inactive vs active customers | **26.85% vs 14.27%** (1.88 times higher) |
| Highest-risk combined groups | Age 46-60 + inactive **68.36%**; Germany + age 46-60 **67.33%** |
| High-Value Churn Ratio | **15.02%** of all churn; churn rate inside the high-value group 24.40% |
| Revenue risk | Customers who left held **24.26%** of all balances (20.37% of customers); Germany accounts for 52.79% of the balance lost |
| No link with churn | Credit score, tenure, credit-card ownership (chi-square, p > 0.05) |

All findings describe associations in this dataset. They do not prove cause.

## Business questions answered

1. What is the overall churn rate?
2. Which customer groups are most likely to churn (country, age, activity, products, gender)?
3. How does churn differ by country, age group and financial profile?
4. Is churn concentrated among high-value customers? (Not mainly, but they do leave.)
5. How much revenue (balance) is at risk from churn?
6. How do churned customers differ from retained customers?
7. What do engagement (activity) and tenure tell us? (Inactivity matters, tenure does not.)
8. Which retention actions should the bank take first?

## Project structure

```
European-Bank-Churn-Analytics/
├── Dataset/
│   ├── European_Bank.csv
│   └── cleaned/
│       ├── European_Bank_Cleaned.csv
│       └── European_Bank_Segmented.csv
├── Python/
│   ├── 01_data_cleaning.py
│   ├── 02_eda.py
│   ├── 03_customer_segmentation.py
│   ├── 04_load_to_mysql.py
│   ├── 05_run_sql_analysis.py
│   ├── 06_statistical_tests.py
│   └── 07_churn_profile_revenue_risk.py
├── SQL/
│   ├── create_database.sql
│   └── data_analysis.sql
├── Dashboard/
│   ├── app.py
│   └── charts.py
├── Reports/
│   ├── Research_Paper.docx
│   ├── Executive_Summary.docx
│   ├── eda_charts/
│   ├── segment_tables/
│   └── sql_results/
├── requirements.txt          (dashboard only, used for deployment)
├── requirements-full.txt     (everything, for running all scripts)
└── README.md
```

## Method

1. **Cleaning:** validate the data (no missing values, duplicates or invalid values), drop `Surname`.
2. **EDA:** churn by country, gender, age, tenure, credit score, balance, activity, products; correlations.
3. **Segmentation:** age, credit score (quartiles), tenure, balance (zero kept separate), activity, and a high-value flag (top 25% balance and above-median salary).
4. **KPIs:** Overall Churn Rate, Segment Churn Rate, High-Value Churn Ratio, Geographic Risk Index, Engagement Drop Indicator.
5. **Deeper analysis:** churn contribution by segment, churned vs retained profile, revenue risk, salary vs balance, chi-square tests.
6. **SQL:** 16 queries on a MySQL-compatible database (MariaDB 10.4), matching the Python results.
7. **Dashboard:** five pages with eight filters (see below).

## Dashboard

| Page | Content |
|---|---|
| Overall Summary | KPIs, retained vs churned, churn by gender, activity and products |
| Geography Analysis | Churn by country, Geographic Risk Index, country x activity |
| Age and Tenure | Churn by age group and tenure, age distribution, new vs long-term customers |
| High-Value Churn Explorer | High-value KPIs, balance and salary analysis, churned customer list |
| Drill-Down and Revenue Risk | Balance lost, churn contribution, customer list for any segment, churned vs retained profile |

Filters: country, gender, age group, credit score, tenure, account balance, customer activity, churn status. All KPIs and charts update automatically.

## How to run

Windows PowerShell, from the project folder:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-full.txt

python Python/01_data_cleaning.py
python Python/02_eda.py
python Python/03_customer_segmentation.py
python Python/06_statistical_tests.py
python Python/07_churn_profile_revenue_risk.py

# optional: database and SQL (needs MySQL or MariaDB running)
python Python/04_load_to_mysql.py
python Python/05_run_sql_analysis.py

streamlit run Dashboard/app.py
```

The dashboard only needs `Dataset/cleaned/European_Bank_Segmented.csv`, created by `03_customer_segmentation.py`. The database scripts ask for your MySQL username and password when they run; no password is stored in the code.

## Deploy on Streamlit Community Cloud

1. Push this project to a public GitHub repository (the cleaned CSV files must be included).
2. Go to share.streamlit.io, sign in with GitHub and choose **Create app**.
3. Select the repository and branch, and set **Main file path** to `Dashboard/app.py`.
4. Deploy. The root `requirements.txt` contains only what the dashboard needs.

## Limitations

- Three countries and one year (2025): no trends over time, not all of Europe.
- The dataset does not say why customers left, so results are associations, not causes.
- Revenue risk uses account balance only; fees, margins and profit are not in the data.
- The groups with three and four products are small (266 and 60 customers).
- Segment cut-offs and the high-value definition are choices made for this project.

## Tools

Python (pandas, NumPy, Matplotlib, Seaborn, SciPy), MySQL-compatible SQL, Streamlit.

## Author

[GANESH KAMBLE]
