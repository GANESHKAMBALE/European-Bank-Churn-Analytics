import re
import pandas as pd
from pathlib import Path
from getpass import getpass
from urllib.parse import quote_plus
from sqlalchemy import create_engine, text

BASE_DIR = Path(__file__).resolve().parent.parent
SQL_FILE = BASE_DIR / "SQL" / "data_analysis.sql"
OUT_DIR = BASE_DIR / "Reports" / "sql_results"
OUT_DIR.mkdir(parents=True, exist_ok=True)

DB_NAME = "european_bank_analytics"
USER = input("MySQL username (usually root): ").strip() or "root"
PASSWORD = quote_plus(getpass("MySQL password (press Enter if blank): "))

engine = create_engine(f"mysql+pymysql://{USER}:{PASSWORD}@localhost:3306/{DB_NAME}")

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)

# Split the .sql file into separate queries
queries = []
for chunk in SQL_FILE.read_text(encoding="utf-8").split(";"):
    lines = chunk.strip().splitlines()
    title = next((l[2:].strip() for l in lines if l.startswith("--")), "Query")
    body = "\n".join(l for l in lines if not l.strip().startswith("--")).strip()
    if body and not body.upper().startswith("USE "):
        queries.append((title, body))

print(f"\nFound {len(queries)} queries in {SQL_FILE.name}\n")

with engine.connect() as conn:
    for i, (title, body) in enumerate(queries, start=1):
        result = pd.read_sql_query(text(body), conn)
        # show whole numbers without .0 (MySQL SUM returns Decimal)
        result = result.apply(lambda c: c.astype(int) if c.dtype == float and (c % 1 == 0).all() else c)
        print("=" * 70)
        print(title)
        print("=" * 70)
        print(result.to_string(index=False))
        print()
        safe = re.sub(r"[^A-Za-z0-9]+", "_", title).strip("_")[:60]
        result.to_csv(OUT_DIR / f"{i:02d}_{safe}.csv", index=False)

print("Done. Results saved in:", OUT_DIR)