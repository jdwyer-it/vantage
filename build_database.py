"""
Vantage - Step 3: load everything into a SQL database and answer business questions.

- Creates data/vantage.db (SQLite) with two tables: customers and customer_reasons
- Runs every query in sql/queries.sql, prints the results, and saves each one
  to the powerbi/ folder as a CSV, along with the full tables, ready for Power BI.
"""
import re
import sqlite3
from pathlib import Path

import pandas as pd

DB = Path("data/vantage.db")
OUT = Path("powerbi")


def main() -> None:
    df = pd.read_csv("data/scored_customers.csv")
    OUT.mkdir(exist_ok=True)

    # One row per (customer, reason) so reasons can be counted and filtered.
    reasons = (df[["customer_id", "top_reasons"]]
               .assign(reason=df.top_reasons.str.split(" | ", regex=False))
               .explode("reason"))
    reasons["reason_rank"] = reasons.groupby("customer_id").cumcount() + 1
    reasons = reasons[reasons.reason != "No strong warning signs"][["customer_id", "reason", "reason_rank"]]

    DB.unlink(missing_ok=True)
    with sqlite3.connect(DB) as con:
        df.to_sql("customers", con, index=False)
        reasons.to_sql("customer_reasons", con, index=False)
        con.execute("CREATE INDEX idx_reasons_customer ON customer_reasons(customer_id)")
        print(f"Built {DB} with {len(df):,} customers and {len(reasons):,} reason rows\n")

        sql_text = Path("sql/queries.sql").read_text()
        for name, query in re.findall(r"-- name: (\w+)\n(.*?)(?=-- name:|\Z)", sql_text, re.S):
            result = pd.read_sql_query(query, con)
            result.to_csv(OUT / f"{name}.csv", index=False)
            print(f"=== {name} ===")
            print(result.head(10).to_string(index=False), "\n")

    # Full tables for Power BI.
    df.drop(columns=["top_reasons"]).to_csv(OUT / "customers.csv", index=False)
    reasons.to_csv(OUT / "customer_reasons.csv", index=False)
    print(f"Saved Power BI files to {OUT}/")


if __name__ == "__main__":
    main()
