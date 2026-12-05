import pandas as pd
from pathlib import Path
from scipy.stats import chi2_contingency

BASE_DIR = Path(__file__).resolve().parent.parent
df = pd.read_csv(BASE_DIR / "Dataset" / "cleaned" / "European_Bank_Segmented.csv")

factors = ["Geography", "Gender", "ActivityStatus", "AgeGroup",
           "NumOfProducts", "CreditSegment", "TenureSegment", "HasCrCard"]

rows = []
for col in factors:
    table = pd.crosstab(df[col], df["Exited"])
    chi2, p, dof, _ = chi2_contingency(table)
    rows.append({"Factor": col, "ChiSquare": round(chi2, 1), "DegreesOfFreedom": dof,
                 "PValue": p, "RelatedToChurn(5%)": "Yes" if p < 0.05 else "No"})

result = pd.DataFrame(rows)
pd.set_option("display.float_format", lambda x: f"{x:.4g}")
print("\n========== CHI-SQUARE TEST OF INDEPENDENCE (factor vs churn) ==========")
print(result.to_string(index=False))
out = BASE_DIR / "Reports" / "segment_tables" / "chi_square_tests.csv"
result.to_csv(out, index=False)
print("\nSaved:", out)