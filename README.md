# E-Commerce Performance Decoder

An end-to-end analytics project on an e-commerce marketplace. Raw CSVs are cleaned with Pandas, stored in PostgreSQL, enriched with SQL feature tables, explored in Python, tested statistically and presented in an interactive Streamlit dashboard.

## Objectives
- Monitor business performance: revenue, orders, customers, sellers, AOV, review score.
- Understand customer behaviour (repeat vs new, spending).
- Analyse product, category and seller performance.
- Measure delivery performance and its effect on customer satisfaction.
- Convert findings into Observation -> Interpretation -> Business Impact insights.

## Project Structure
```
data/raw/, data/cleaned/        # CSVs (git-ignored)
notebooks/                      # 01_data_understanding ... 07_statistical_analysis
src/                            # app.py, database.py, utils.py
output/                         # saved charts
.env.example, .gitignore, requirements.txt, README.md
```

## Setup
1. Create an environment and install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate          # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Create a PostgreSQL database.
3. Update `.env` and fill in your credentials (never commit `.env`):
   ```
   db_host=localhost
   db_port=your_port
   db_name=database_name
   db_user=user_name
   db_password=your_password
   ```
4. Put the 9 CSV files in `data/raw/`.


Run the database.py file to create the db , then run notebooks in order 01 -> 04 and launch the dashboard:
```bash
streamlit run streamlit/app.py
```

## Key Findings

### Statistical tests (alpha = 0.05)

| Test | Result | Decision |
|---|---|---|
| t-test: delivery status vs review score | On-time mean 4.29 (n = 88,163) vs delayed mean 2.57 (n = 7,661); difference 1.73; t = 89.38; p < 0.000001 | Reject H0 |
| One-way ANOVA: category vs order value | 62 categories (30+ orders each); F = 178.90; p < 0.000001 | Reject H0 |
| Chi-square: payment method vs order status | chi2 = 211.51; df = 21; p < 0.000001 | Reject H0 |

### EDA highlights
- Average review score is 3.92 and about 8.3% of delivered orders arrive late.
- Review score correlates negatively with delivery days (-0.27) and delivery delay (-0.17); order value is only weakly related to review score (-0.07).
- Highest average order value categories: computers (about 1,236), small appliances / home ovens and coffee makers (about 647), home appliances 2 (about 476).
- Credit card is the most used payment method, followed by boleto, voucher and debit card. Most orders are delivered; cancellations and unavailable orders are a small share.

### Insights and recommendations

| Observation | Interpretation | Business impact | Recommendation |
|---|---|---|---|
| Delayed orders score about 1.7 points lower than on-time orders | Late delivery strongly drives dissatisfaction | Lower ratings, reputation risk, fewer repeat purchases | Proactive delay notifications; monitor delays by seller, category and state; review repeat-late sellers |
| Order value differs significantly across categories | Categories have very different price levels | One pricing/promotion strategy will not fit all | Bundle high-value categories; cross-sell in low-value ones |
| Payment method is associated with order status | Some methods may link to more cancellations or unavailability | Affects order completion and conversion | Investigate high-cancellation methods; improve checkout reliability |
| Most customers order once (see dashboard: Repeat vs New) | Retention is limited | Growth depends on costly new-customer acquisition | Loyalty/referral programmes, personalised follow-ups |
| Seller revenue is unevenly distributed (see dashboard: Seller Revenue) | A few sellers drive much of revenue | Revenue opportunity and concentration risk | Retain top sellers; diversify; set delivery and rating thresholds |
| Revenue and delay rates vary by state | Location shapes demand and experience | Location-specific strategy can improve efficiency | Fix logistics in high-delay states; regional promotions |

Note: a statistically significant p-value with very large samples does not by itself mean a large effect. The t-test's 1.7-point gap is large in practice; for ANOVA and chi-square, also report effect sizes (eta-squared, Cramer's V) and check assumptions (the delayed group has higher variance, which is why Welch's test is used).

## Dashboard Sections
Business Overview, Sales Analysis, Customer Analysis, Seller & Product, Delivery Analysis, Customer Experience, Business Insights.

## Security
Credentials live only in `.env` (git-ignored). Do not commit datasets, passwords or secrets.

## Tech Stack
Python, Pandas, NumPy, Matplotlib, Seaborn, Plotly, PostgreSQL (psycopg2, SQLAlchemy), Streamlit, python-dotenv.
