# 🏦 Vantage — Customer Retention for Young Bank Customers

**Vantage predicts which young bank customers (ages 18–26) are about to leave, shows how much money is at risk, explains why in plain English, and suggests the offer most likely to keep them.**

![Vantage overview](screenshots/overview.webp)

![Priority call list](screenshots/call-list.webp)

Young customers are worth decades of business to a bank, but they switch easily to apps like Cash App and Chime. Vantage helps a bank find them before they're gone.

## Results
- **0.92 ROC-AUC** on 1,250 customers the model never saw
- Calling only the **riskiest 20%** of customers catches **75%** of the people about to leave
- Flags **~$126K/year** in revenue at risk across 5,000 customers

- Customers whose paycheck goes elsewhere leave at **3×** the rate (30% vs 10%)

## How it works
1. **Data** – `generate_data.py` creates 5,000 realistic synthetic customers (no real data used).
2. **Model** – `train_model.py` trains a logistic regression on 9 behaviour signals and scores every customer.
3. **Explain** – each score is broken into its top reasons, matched to a retention offer.
4. **SQL** – `build_database.py` loads everything into a SQLite database and runs the business questions in `sql/queries.sql` (money at risk by reason, offer plan, call list and more).
5. **Dashboard** – a 3-page **Power BI** report (overview, call list, customer profile). Build steps are in `POWERBI_GUIDE.md`.
   A quick Python version is also included: `app.py` (Streamlit).

### Warning signs Vantage watches
| Signal | Why it matters |
|---|---|
| Balance dropping | Money is moving elsewhere |
| Account going quiet | No recent transactions |
| Fewer transactions | Using the account less |
| Money sent to Cash App / Chime / Venmo | Switching to another app |
| Overdraft fees | Frustration — a reason to leave |
| Fewer app logins | Losing interest |
| Paycheck no longer deposited | Strongest sign they've moved |

## Run it
```bash
pip install -r requirements.txt
python generate_data.py
python train_model.py
python build_database.py
```
Then open Power BI Desktop and follow `POWERBI_GUIDE.md`.
Optional Python dashboard: `python -m streamlit run app.py`

## Tech
Python · pandas · scikit-learn · SQL (SQLite) · Power BI · Streamlit

*Built by Johnathan Dwyer — CIS (AI Analytics for Business), Georgia State University*
