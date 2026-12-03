"""
Vantage - Step 2: train the churn model and score every customer.

- Trains a logistic regression (easy to explain to a business audience).
- Prints accuracy metrics you can put on your resume.
- Saves data/scored_customers.csv with: churn probability, money at risk,
  the top reasons each customer is drifting, and a suggested retention offer.
"""
import json

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FEATURES = [
    "balance_trend_pct", "days_since_last_txn", "monthly_txn_count",
    "pct_outflow_to_apps", "overdraft_fees_90d", "app_logins_30d",
    "paycheck_direct_deposit", "months_with_bank", "is_student",
]

# Plain-English reason + the offer that addresses it, for each risk signal.
REASONS = {
    "balance_trend_pct": ("Balance has been dropping", "Savings boost: +1% APY on new deposits for 6 months"),
    "days_since_last_txn": ("Account has gone quiet", "Re-engagement: $10 cash back on next 5 card purchases"),
    "monthly_txn_count": ("Using the account less often", "Re-engagement: $10 cash back on next 5 card purchases"),
    "pct_outflow_to_apps": ("Moving money to Cash App, Chime or Venmo", "Instant free transfers + Zelle promo"),
    "overdraft_fees_90d": ("Recently hit with overdraft fees", "Refund last fee + free overdraft protection"),
    "app_logins_30d": ("Opening the banking app less", "Push a budgeting-tool feature tour in the app"),
    "paycheck_direct_deposit": ("Paycheck no longer lands here", "$100 bonus for switching direct deposit back"),
    "months_with_bank": ("Newer customer, not settled in yet", "Welcome call + first-year fee waiver"),
    "is_student": ("Student, likely to shop around", "Student account perks: no fees until graduation"),
}

# Rough yearly value of a customer to the bank (deposits + card interchange).
DEPOSIT_MARGIN = 0.03
INTERCHANGE_RATE = 0.015


def main() -> None:
    df = pd.read_csv("data/customers.csv")
    X, y = df[FEATURES], df["churned"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, stratify=y, random_state=7)

    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    model.fit(X_tr, y_tr)

    proba_te = model.predict_proba(X_te)[:, 1]
    pred_te = proba_te >= 0.5
    # "Top 20% riskiest" catch rate: how much churn you catch by calling only 1 in 5 customers.
    cutoff = np.quantile(proba_te, 0.80)
    top20_catch = y_te[proba_te >= cutoff].sum() / y_te.sum()
    metrics = {
        "roc_auc": round(roc_auc_score(y_te, proba_te), 3),
        "precision": round(precision_score(y_te, pred_te), 3),
        "recall": round(recall_score(y_te, pred_te), 3),
        "top20_catch_rate": round(float(top20_catch), 3),
        "test_customers": int(len(y_te)),
    }

    # Score everyone and explain each score.
    scaler = model.named_steps["standardscaler"]
    coefs = model.named_steps["logisticregression"].coef_[0]
    contrib = scaler.transform(X) * coefs  # how much each signal pushes risk up (+) or down (-)

    df["churn_probability"] = model.predict_proba(X)[:, 1].round(3)
    df["annual_value"] = (df.avg_balance * DEPOSIT_MARGIN + df.monthly_card_spend * 12 * INTERCHANGE_RATE).round(2)
    df["money_at_risk"] = (df.churn_probability * df.annual_value).round(2)

    reasons, offers = [], []
    for row in contrib:
        top = [FEATURES[i] for i in np.argsort(row)[::-1][:3] if row[i] > 0.15]
        reasons.append(" | ".join(REASONS[f][0] for f in top) or "No strong warning signs")
        offers.append(REASONS[top[0]][1] if top else "No action needed")
    df["top_reasons"] = reasons
    df["suggested_offer"] = offers
    df["risk_level"] = pd.cut(df.churn_probability, [0, 0.3, 0.6, 1.0], labels=["Low", "Medium", "High"], include_lowest=True)

    df.to_csv("data/scored_customers.csv", index=False)
    joblib.dump(model, "data/vantage_model.joblib")
    with open("data/metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)

    print("Model results on unseen customers:")
    for k, v in metrics.items():
        print(f"  {k}: {v}")
    print(f"\nHigh-risk customers: {(df.risk_level == 'High').sum():,}")
    print(f"Total yearly money at risk: ${df.money_at_risk.sum():,.0f}")
    print("Saved data/scored_customers.csv")


if __name__ == "__main__":
    main()
