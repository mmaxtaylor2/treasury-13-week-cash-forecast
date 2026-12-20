# 13-Week Cash Forecast

**[Live app](https://treasury-13-week-cash-forecast.streamlit.app/)**: run your own stress test in the browser.

A weekly treasury forecast for a simulated company with a $25M revolving credit line. It rolls cash forward 13 weeks, draws or repays the credit line to hold a $5M cash floor, and tests the lender's limits every week.

**Tools:** Python (pandas) · Streamlit · Power BI (DAX)

![Liquidity by scenario](assets/liquidity_by_scenario.svg)

## The Story (STAR)

**Situation.** A company with $12.1M of cash across 5 bank accounts in three currencies has an $8M acquisition earnout coming due, and its lender requires at least $10M of liquidity (cash plus unused credit line) at all times.

**Task.** Find out which shocks the business can absorb over the next quarter, and which one would break the lender's minimum.

**Action.**
- Consolidated the 5 bank accounts into USD and rolled weekly receipts against payroll, vendors, rent, taxes, capex and the earnout
- Automated the credit line: draw to hold the $5M cash floor, repay with any excess, charge interest at SOFR + 2.75%
- Tested the lender's three limits every week: net debt to EBITDA, interest coverage, and minimum liquidity
- Ran six scenarios, including customers paying two weeks late and the earnout being pulled forward to week 8

**Result.**

| Scenario | Lowest liquidity | Room above $10M minimum | Peak credit line draw |
|---|---|---|---|
| Base case | $25.7M | $15.7M | $4.3M |
| Customers pay 2 weeks late | $19.8M | $9.8M | $10.2M |
| Collections 20% short | $18.4M | $8.4M | $11.6M |
| Pay 2 weeks late + $8M earnout in week 8 | $11.8M | $1.8M | $18.2M |
| Collections 20% short + $8M earnout in week 8 | $10.4M | $0.4M | $19.6M |
| Collections 25% short + $8M earnout in week 8 | $8.5M | **Below the minimum in weeks 11 and 13** | $21.5M |

- **Two weeks of late payments costs $5.95M** of collections inside the quarter, and the credit line absorbs it.
- **The earnout is the swing factor.** Any collections problem plus an early earnout pushes liquidity within $2M of the lender minimum.
- **The decision:** negotiate the earnout's timing, or line up a collections push before week 8.

## Dashboard

Dashboard preview, drawn from the same data and measures as the Power BI report in [`powerbi/`](powerbi/).

![Liquidity outlook](powerbi/screenshots/1_liquidity_outlook.png)

![Scenarios](powerbi/screenshots/2_scenarios.png)

## What the Forecast Changes

| Question | Without it | With it |
|---|---|---|
| How much cash do we have? | Five bank portals in three currencies | One USD position |
| When do we need the credit line? | Found out when cash runs short | Draws and repayments planned week by week |
| Are we safe with the lender? | Checked at quarter end | Tested every week, under every scenario |

## How It Works

```bash
pip install -r requirements.txt
python src/forecast.py          # scenarios -> data/forecast_output.csv
python src/export_powerbi.py    # Power BI tables and the chart above
streamlit run app.py
```

- **Lender limits** (the loan's covenants): net leverage at or below 4.0x, interest coverage at or above 2.5x, liquidity at or above $10M
- **Data:** SOFR is real (FRED, Dec 2026). The company itself is simulated.
- **Power BI:** project in `powerbi/` (2 pages: liquidity outlook and scenario comparison). Open the `.pbip` in Power BI Desktop and refresh.

This repo merges three earlier projects into one workflow: [Corporate Treasury Dashboard](https://github.com/mmaxtaylor2/Corporate-Treasury-Command-Dashboard), [Liquidity Management System](https://github.com/mmaxtaylor2/Liquidity-Management-System) and [Revolver Interest Rate Model](https://github.com/mmaxtaylor2/Revolving-Credit-Facility---Interest-Rate-Exposure-Model).

Formulas, data files and caveats: [METHODOLOGY.md](METHODOLOGY.md)

## Pipeline

```mermaid
flowchart LR
    A["Bank balances<br/>+ FX rates"] --> C["forecast.py<br/>13-week roll-forward"]
    B["Weekly cash flows<br/>+ credit line terms"] --> C
    C --> D{"Below $5M<br/>cash floor?"}
    D -->|yes| E["Draw revolver"]
    D -->|no| F["Repay revolver"]
    E --> G{"Lender tests<br/>every week"}
    F --> G
    G --> H["6 stress scenarios"]
    H --> I["Streamlit app"]
    H --> J["export_powerbi.py"] --> K["Power BI<br/>2 pages"]
```

**Skills:** treasury · 13-week cash forecasting · liquidity management · revolving credit · scenario analysis · Python · Streamlit · Power BI
