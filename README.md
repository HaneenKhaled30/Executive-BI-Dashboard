# 📊 Executive BI Dashboard – Online Retail

**Assignment 3: Build & Deploy Your Executive BI Dashboard**

An interactive, dark-themed executive dashboard built with **Streamlit, Pandas, NumPy, Plotly and Statsmodels**. It analyses one year of real transactions from a UK online gift retailer and lets executives slice revenue by date, country and product, with KPI cards, charts, auto-generated insights and a filtered CSV export.

## Business problem

Leadership needs a fast answer to: *How is revenue trending, which markets and products drive it, how much is lost to returns, and where should we invest next?* The raw transaction log (500k+ lines) can't answer that on its own. It contains duplicates, fees, adjustments, cancelled invoices and missing customer IDs. The dashboard cleans the data once and exposes the answers interactively.

## Dataset

- **Source:** [UCI Machine Learning Repository – Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail) (file: `data/Online Retail.xlsx`)
- **Period:** 1 Dec 2010 – 9 Dec 2011 (**December 2011 is a partial month**; the dashboard flags it and excludes it from trend/MoM insights)
- **Raw size:** 541,909 rows × 8 columns, 38 countries, currency GBP

| Column | Meaning |
|---|---|
| `InvoiceNo` | Invoice number; a leading `C` marks a cancellation |
| `StockCode` | Product code |
| `Description` | Product name |
| `Quantity` | Units per line (negative on cancellations) |
| `InvoiceDate` | Date and time of the invoice |
| `UnitPrice` | Price per unit (£) |
| `CustomerID` | Customer identifier (missing on ~25% of rows) |
| `Country` | Customer country |

The dataset has **no Profit and no Product Category columns**, so none are used or invented. `Revenue = Quantity × UnitPrice` is derived.

### Data-cleaning decisions (`clean_data.py` → `data/cleaned_retail.csv`)

| Step | Rows |
|---|---:|
| Raw rows | 541,909 |
| Removed exact duplicate rows | 5,268 |
| Removed rows with `UnitPrice <= 0` (adjustments, bad-debt entries, write-offs; includes 3 negative-price `A…` invoices) | 2,512 |
| Removed non-product lines: StockCodes `POST, DOT, M, C2, D, S, B, PADS, BANK CHARGES, AMAZONFEE, CRUK` (postage, fees, manual entries) | 2,893 |
| Unparseable dates / zero quantities / sign contradicting invoice type | 0 |
| **Final rows** | **531,236** |

Other decisions:
- **Cancelled invoices / returns:** the 8,668 lines on `C…` invoices are **kept** and flagged `TransactionType = Return` (negative Quantity and Revenue). Everything else is `Sale`. Headline **Net Revenue = sales + returns**; Orders, Customers and Average Order Value use sales only, so a cancellation never counts as an order.
- **Missing CustomerID (131,580 rows):** kept, since the revenue is real, but excluded from the Customers KPI. Customer IDs cover about 85% of sales revenue.
- **Descriptions:** upper-cased and standardised to the most frequent description per StockCode (650 codes had more than one spelling).
- **Dates:** `InvoiceDate` converted to datetime; `Month` is derived at load time.

## Dashboard features

- **Sidebar filters:** date range, country (multi-select), product (multi-select). All KPIs, insights, charts, drilldown and the export use the same filtered DataFrame. Empty selections show a clear message.
- **KPI cards:** Net Revenue, Orders, Customers, Units Sold, Average Order Value. Each shows a percentage change calculated from real data: the preceding window of equal length when the dataset covers it, otherwise the latest complete month vs. the month before. The comparison basis is always stated under the cards; nothing is fabricated.
- **Charts (Plotly):** monthly net revenue trend; top-10 countries and top-10 products; units-vs-revenue scatter with a Statsmodels OLS log-log fit; product drilldown (monthly revenue and country split).
- **Automated insights:** top market, best product, concentration, latest complete-month change, peak month, OLS revenue trend with p-value, returns rate, all computed from the filtered data.
- **Download:** the currently filtered dataset as CSV.
- **Design system (`theme.py`):** a dark executive theme with a coordinated palette (cyan / blue / purple accents, green-coral-amber for positive / negative / warning), accent-coloured KPI cards with delta pills, icon-led insight cards, gradient bar charts and a themed sidebar. Restyle the whole dashboard by editing the palette constants at the top of `theme.py` (and `.streamlit/config.toml` for native widget colours).

## Screenshots

> The screenshots below predate the visual redesign. Re-capture them with `streamlit run app.py` to show the current look.

| Overview | Comparison | Relationship & drilldown |
|---|---|---|
| ![Overview](screenshots/01_overview.png) | ![Comparison](screenshots/02_comparison.png) | ![Relationship](screenshots/03_relationship_drilldown.png) |

## Live deployment

**Live app URL:** _<paste your Streamlit Community Cloud URL here after deployment>_

## Technologies

Python 3.11+, Streamlit, Pandas, NumPy, Plotly, Statsmodels, OpenPyXL (only needed to re-read the Excel source).

## Installation

```bash
git clone <your-repo-url>
cd Executive-BI-Dashboard
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run the application

```bash
streamlit run app.py
```

Open http://localhost:8501. To regenerate the cleaned dataset from the Excel file (takes ~30 s):

```bash
python clean_data.py
```

If `data/cleaned_retail.csv` is missing, the app rebuilds it automatically from `data/Online Retail.xlsx` on first load.

## Deploy to Streamlit Community Cloud

1. **Create a GitHub repository:** on github.com click **New repository**, name it `Executive-BI-Dashboard`, keep it **Public** (the free Streamlit tier deploys from public repos), and do not add a README (you already have one).
2. **Upload the project:** from the project folder run
   ```bash
   git init
   git add .
   git commit -m "Executive BI dashboard"
   git branch -M main
   git remote add origin https://github.com/<your-username>/Executive-BI-Dashboard.git
   git push -u origin main
   ```
   `.venv/`, `.env` and `.streamlit/secrets.toml` are git-ignored. `data/cleaned_retail.csv` is ~52 MB (under GitHub's 100 MB limit, near its 50 MB warning threshold), which is expected.
3. **Connect GitHub to Streamlit:** go to https://share.streamlit.io, sign in with GitHub, and authorise access to your repository.
4. **Deploy `app.py`:** click **Create app → Deploy a public app from GitHub**, pick the repository, branch `main`, main file path `app.py`, then **Deploy**.
5. **Get the public URL:** once the build finishes, the app opens at `https://<your-app-name>.streamlit.app`. Copy it into the "Live app URL" line above and commit.

## Business recommendations (from this analysis)

1. **Plan inventory, staffing and campaigns for the Sep–Nov peak.** September to November 2011 produced 37.5% of net revenue across the 12 complete months, averaging £1.17M/month versus £648K/month from Dec 2010 to Aug 2011. November orders (2,751) were more than double August's (1,339). Start stock build-up and marketing in August. *Caveat: there is only one year of data, so seasonality cannot be separated from underlying growth.*
2. **Grow international wholesale accounts.** The UK is 84.8% of net revenue, so the business is highly exposed to one market. Orders outside the UK are worth more: £813 average order value vs £487 in the UK. Five markets (Netherlands, EIRE, Germany, France, Australia) make up 71% of non-UK revenue, so account management and tailored offers there are the most efficient place to start. *Caveat: non-UK volume is small (1,872 orders), so test before scaling.*
3. **Protect and develop repeat customers, and fix customer-ID capture.** Among identified customers, the top 10% generate 61% of revenue, and the 65% who ordered more than once generate 93% of it. Introduce loyalty or trade-account benefits for repeat buyers and review the large bulk-order returns: two reversed orders (a £168K paper-craft order and a £77K ceramic-jar order) account for about half of all returned value (£476K, 4.6% of gross sales). About 15% of sales revenue has no customer ID, which limits retention analysis; capturing IDs at checkout would close that gap.

## Project structure

```
Executive-BI-Dashboard/
├── data/
│   ├── Online Retail.xlsx
│   └── cleaned_retail.csv
├── screenshots/
├── .streamlit/
│   └── config.toml
├── app.py            # layout, data, KPIs, insights, charts
├── theme.py          # design system: palette, CSS, HTML components, Plotly styling
├── clean_data.py
├── requirements.txt
├── .gitignore
└── README.md
```
