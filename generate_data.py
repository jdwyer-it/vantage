"""
Vantage - Step 1: generate realistic fake bank customers.

Creates data/customers.csv with ~5,000 young customers (ages 18-26) and
whether they left the bank ("churned") in the following 90 days.
The data is synthetic, so no real customer information is used.
"""
from pathlib import Path

import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)
N = 5000

FIRST = ["Jordan", "Taylor", "Alex", "Morgan", "Jaylen", "Aaliyah", "Marcus", "Destiny",
         "Chris", "Imani", "Tyler", "Kayla", "Andre", "Brianna", "Devin", "Maya",
         "Isaiah", "Nia", "Elijah", "Zoe", "Caleb", "Jasmine", "Malik", "Sofia"]
LAST = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Davis", "Miller", "Wilson",
        "Moore", "Jackson", "Martin", "Lee", "Harris", "Clark", "Lewis", "Walker"]


def main() -> None:
    age = RNG.integers(18, 27, N)
    is_student = (age <= 22) & (RNG.random(N) < 0.75)
    months_with_bank = np.clip(RNG.gamma(2.0, 14, N), 1, 120).round()

    avg_balance = np.round(RNG.lognormal(6.6, 1.0, N), 2)                 # ~$750 median
    balance_trend_pct = np.round(RNG.normal(0, 25, N).clip(-95, 150), 1)  # 3-month change
    monthly_card_spend = np.round(RNG.lognormal(6.0, 0.7, N), 2)
    monthly_txn_count = RNG.poisson(28, N)
    days_since_last_txn = RNG.exponential(6, N).round().astype(int)
    paycheck_direct_deposit = RNG.random(N) < np.where(is_student, 0.45, 0.7)
    pct_outflow_to_apps = np.round(RNG.beta(2, 6, N) * 100, 1)           # Cash App, Chime, Venmo...
    overdraft_fees_90d = RNG.poisson(0.6, N)
    app_logins_30d = RNG.poisson(14, N)

    # Some customers are already drifting away: make their behaviour show it.
    drifting = RNG.random(N) < 0.22
    balance_trend_pct[drifting] -= RNG.uniform(20, 60, drifting.sum())
    monthly_txn_count[drifting] = (monthly_txn_count[drifting] * RNG.uniform(0.2, 0.7, drifting.sum())).astype(int)
    days_since_last_txn[drifting] += RNG.integers(5, 40, drifting.sum())
    pct_outflow_to_apps[drifting] = np.clip(pct_outflow_to_apps[drifting] + RNG.uniform(10, 45, drifting.sum()), 0, 100)
    app_logins_30d[drifting] = (app_logins_30d[drifting] * RNG.uniform(0.1, 0.6, drifting.sum())).astype(int)
    paycheck_direct_deposit[drifting & (RNG.random(N) < 0.55)] = False
    overdraft_fees_90d[drifting] += RNG.poisson(0.8, drifting.sum())

    # Hidden "true" churn risk -> did they actually leave? (adds noise like real life)
    logit = (
        -2.4
        - 0.025 * balance_trend_pct
        + 0.045 * days_since_last_txn
        - 0.035 * monthly_txn_count
        + 0.035 * pct_outflow_to_apps
        + 0.45 * overdraft_fees_90d
        - 0.06 * app_logins_30d
        - 1.1 * paycheck_direct_deposit
        - 0.008 * months_with_bank
        + 0.3 * is_student
    )
    churned = RNG.random(N) < 1 / (1 + np.exp(-logit))

    df = pd.DataFrame({
        "customer_id": [f"VC{100000 + i}" for i in range(N)],
        "name": [f"{RNG.choice(FIRST)} {RNG.choice(LAST)}" for _ in range(N)],
        "age": age,
        "is_student": is_student.astype(int),
        "months_with_bank": months_with_bank.astype(int),
        "avg_balance": avg_balance,
        "balance_trend_pct": balance_trend_pct,
        "monthly_card_spend": monthly_card_spend,
        "monthly_txn_count": monthly_txn_count,
        "days_since_last_txn": days_since_last_txn,
        "paycheck_direct_deposit": paycheck_direct_deposit.astype(int),
        "pct_outflow_to_apps": pct_outflow_to_apps,
        "overdraft_fees_90d": overdraft_fees_90d,
        "app_logins_30d": app_logins_30d,
        "churned": churned.astype(int),
    })

    Path("data").mkdir(exist_ok=True)
    df.to_csv("data/customers.csv", index=False)
    print(f"Saved {len(df):,} customers to data/customers.csv  (churn rate {df.churned.mean():.1%})")


if __name__ == "__main__":
    main()
