# Building the Vantage dashboard in Power BI

About 1–2 hours. Do the steps in order.

## 0. Get the data ready
In the Visual Studio terminal, inside the vantage folder:
```
python build_database.py
```
This builds the SQL database (`data/vantage.db`), runs the business queries in `sql/queries.sql`, and saves everything Power BI needs into the `powerbi` folder.

## 1. Install Power BI Desktop
Free from the Microsoft Store: search **Power BI Desktop** → Get. Open it and close the welcome pop-up (you don't need to sign in to build).

## 2. Apply the Vantage colours
**View** tab → **Themes** dropdown → **Browse for themes** → pick `powerbi/vantage_theme.json`.
This gives it a gold-and-charcoal private-bank look, so it doesn't look like a default dashboard.

## 3. Load the data
1. **Home** → **Get data** → **Text/CSV** → pick `powerbi/customers.csv` → **Load**.
2. Do the same for `powerbi/customer_reasons.csv`.

## 4. Connect the two tables
1. Click the **Model view** icon on the left (looks like three linked boxes).
2. If there's no line between the tables, drag `customer_id` from **customers** onto `customer_id` in **customer_reasons**.
3. Double-click the line → set **Cross filter direction** to **Both** → OK.

## 5. Add the measures (the KPIs)
Go back to **Report view**. Click the **customers** table in the Data pane on the right, then **Home** → **New measure**, and paste each one (one at a time):

```DAX
Total Customers = COUNTROWS(customers)
```
```DAX
Money at Risk = SUM(customers[money_at_risk])
```
```DAX
High Risk Customers = CALCULATE(COUNTROWS(customers), customers[risk_level] = "High")
```
```DAX
Avg Chance of Leaving = AVERAGE(customers[churn_probability])
```
```DAX
Churn Rate = AVERAGE(customers[churned])
```
Format them: click a measure, then in the **Measure tools** ribbon set **Money at Risk** to Currency and **Avg Chance of Leaving** and **Churn Rate** to Percentage.

Then add one **New column** (not measure) on the customers table:
```DAX
Paycheck = IF(customers[paycheck_direct_deposit] = 1, "Deposited here", "Goes elsewhere")
```

## 6. Page 1 – "Overview"
Rename the page (double-click the tab at the bottom) to **Overview**.

| Visual | How to build it |
|---|---|
| 4 KPI cards across the top | **Card** visual ×4: Total Customers, High Risk Customers, Money at Risk, Avg Chance of Leaving |
| Money at risk by risk level | **Donut chart**: Legend = risk_level, Values = Money at Risk |
| Why customers are leaving | **Bar chart**: Y-axis = customer_reasons → reason, X-axis = Money at Risk. Sort descending |
| The paycheck insight | **Column chart**: X-axis = Paycheck, Y-axis = Churn Rate |
| Risk by age | **Line chart**: X-axis = age, Y-axis = Avg Chance of Leaving |
| Filters | **Slicer** ×2: risk_level, is_student |

Add a **Text box** title at the top: **Vantage — Young Customer Retention**.

## 7. Page 2 – "Call List"
New page (the **+** at the bottom), name it **Call List**.
1. **Table** visual with: customer_id, name, age, risk_level, churn_probability, money_at_risk, suggested_offer.
2. Click the **money_at_risk** column header in the table to sort highest first.
3. Conditional formatting: in the Visualizations pane, right-click **churn_probability** → **Conditional formatting** → **Data bars**.
4. Add a **Slicer** on suggested_offer so a team can pull "everyone getting the overdraft refund".

## 8. Page 3 – "Customer Profile"
New page, name it **Customer Profile**.
1. **Slicer** on name → in Format, set Style to **Dropdown** and turn on **Search**.
2. **Cards**: Avg Chance of Leaving, Money at Risk, and a card with suggested_offer (First).
3. **Table** with customer_reasons → reason and reason_rank, sorted by reason_rank.
4. **Multi-row card** with balance_trend_pct, days_since_last_txn, pct_outflow_to_apps, overdraft_fees_90d, app_logins_30d, Paycheck.

Pick a customer in the slicer and the whole page shows their story.

## 9. Save and show it off
1. **File** → **Save as** → `Vantage.pbix` in the vantage folder.
2. Take a screenshot of each page (Windows key + Shift + S) and save them into a `screenshots` folder.
3. Put the folder on GitHub with the screenshots in the README. Recruiters look at pictures first.

## Resume bullet (copy this)
**Vantage – Customer Retention Analytics** | Python, SQL, scikit-learn, Power BI
- Built a churn model for young bank customers (0.92 ROC-AUC); targeting the riskiest 20% reaches 75% of customers about to leave
- Designed a SQLite database and 7 SQL queries that size ~$126K in yearly revenue at risk and show that customers whose paycheck goes elsewhere leave at 3× the rate
- Built a 3-page Power BI dashboard with a prioritised call list, plain-English risk reasons and a targeted retention offer per customer
