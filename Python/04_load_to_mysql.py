import pandas as pd
from pathlib import Path
from getpass import getpass
from urllib.parse import quote_plus
from sqlalchemy import create_engine, text

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "Dataset" / "cleaned" / "European_Bank_Segmented.csv"

DB_NAME = "european_bank_analytics"
HOST = "localhost"
PORT = 3306
USER = input("MySQL username (usually root): ").strip() or "root"
PASSWORD = quote_plus(getpass("MySQL password (hidden while typing): "))

df = pd.read_csv(INPUT_FILE)
print("Loaded CSV:", df.shape)

# Step 1: create the database
server_engine = create_engine(f"mysql+pymysql://{USER}:{PASSWORD}@{HOST}:{PORT}/")
with server_engine.begin() as conn:
    conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}"))
print("Database ready:", DB_NAME)

# Step 2: write the customers table
engine = create_engine(f"mysql+pymysql://{USER}:{PASSWORD}@{HOST}:{PORT}/{DB_NAME}")
df.to_sql("customers", engine, if_exists="replace", index=False, chunksize=1000)

# Step 3: primary key and verification
with engine.begin() as conn:
    conn.execute(text("ALTER TABLE customers ADD PRIMARY KEY (CustomerId)"))
    rows = conn.execute(text("SELECT COUNT(*) FROM customers")).scalar()
    churned = conn.execute(text("SELECT SUM(Exited) FROM customers")).scalar()

print("\nRows in MySQL table :", rows)
print("Churned customers   :", churned)
print("Expected            : 10000 rows, 2037 churned")
