# 13-Week Cash Forecast

**Skills:** Python (pandas) · Streamlit · Power BI (DAX) · cash forecasting · liquidity management · scenario analysis

**Keywords:** Cash forecasting · Liquidity management · Revolving credit facility · Debt compliance · Stress testing

**[Live app](https://treasury-13-week-cash-forecast.streamlit.app/)**: run your own stress test in the browser.

I built a weekly treasury forecast for a simulated company with $12.1M of cash across 5 bank accounts, a $25M credit line, and an $8M acquisition earnout coming due. It rolls cash forward 13 weeks, draws or repays the credit line to hold a $5M cash floor, and checks the lender's limits every week, including a $10M minimum liquidity.

![Liquidity outlook](powerbi/screenshots/1_liquidity_outlook.png)

**What I found**
- In the base case, liquidity never drops below $25.7M.
- Customers paying two weeks late costs $5.95M of collections inside the quarter, and the credit line absorbs it.
- The earnout matters most. Late payments plus an earnout pulled into week 8 leaves only $1.8M above the lender minimum.
- Only the severe case (collections 25% short plus the early earnout) breaks the minimum, in weeks 11 and 13.
- So the move is to push back the earnout's timing, or start a collections push before week 8.

![Scenarios](powerbi/screenshots/2_scenarios.png)

The dashboard pages are previews drawn from the same data and measures as the Power BI report in [`powerbi/`](powerbi/).

**Run it:** `pip install -r requirements.txt`, then `python src/forecast.py` and `streamlit run app.py`. For Power BI, run `python src/export_powerbi.py`, then open the `.pbip` in `powerbi/` and refresh.

**Notes:** The company is simulated; SOFR is real (FRED, Dec 2026). Lender limits: net leverage at or below 4.0x, interest coverage at or above 2.5x, liquidity at or above $10M. Formulas and caveats are in [METHODOLOGY.md](METHODOLOGY.md). This repo combines three earlier projects: [Corporate Treasury Dashboard](https://github.com/mmaxtaylor2/Corporate-Treasury-Command-Dashboard), [Liquidity Management System](https://github.com/mmaxtaylor2/Liquidity-Management-System) and [Revolver Interest Rate Model](https://github.com/mmaxtaylor2/Revolving-Credit-Facility---Interest-Rate-Exposure-Model).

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
