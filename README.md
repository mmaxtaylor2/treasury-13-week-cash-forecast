# 13-Week Cash Forecast & Debt Covenant Tracker

**[Live app](https://treasury-13-week-cash-forecast.streamlit.app/)**: try your own stress test in the browser.

Rolls a company's cash forward 13 weeks. It draws or repays a revolver to hold a minimum cash balance, and flags any week that would break a debt covenant.

![13-week liquidity vs covenant](assets/liquidity_vs_covenant.svg)

## Results

| Scenario | Min liquidity | Peak revolver draw | Covenants |
|---|---|---|---|
| Base case | $25.7M | $4.3M | All pass |
| Collections slip 20% | $18.4M | $11.6M | All pass |
| Slip 20% + $8M earnout in week 8 | $10.4M | $19.6M | Pass, $0.4M headroom |
| Slip 25% + $8M earnout in week 8 | $8.5M | $21.5M | **Breach in weeks 11 and 13** |

- **Takeaway:** the business can absorb weak collections *or* an early earnout, but not both
- **What to negotiate:** the earnout's timing

## How It Works

- **Cash:** consolidates 5 bank accounts in USD, EUR and GBP into USD
- **Weekly roll:** nets customer receipts against payroll, vendors, rent, taxes, capex and the earnout
- **Revolver:** draws to hold a $5M cash floor and repays with any excess, at SOFR + 275 bps
- **Covenant tests (every week):** net leverage ≤ 4.0x, interest coverage ≥ 2.5x, liquidity ≥ $10M

**Data:** SOFR is real (FRED, Dec 2026). The company itself is simulated.

## Run It

```bash
pip install -r requirements.txt
python src/forecast.py
streamlit run app.py
```

This repo merges three earlier projects into one workflow: [Corporate Treasury Dashboard](https://github.com/mmaxtaylor2/Corporate-Treasury-Command-Dashboard), [Liquidity Management System](https://github.com/mmaxtaylor2/Liquidity-Management-System) and [Revolver Interest Rate Model](https://github.com/mmaxtaylor2/Revolving-Credit-Facility---Interest-Rate-Exposure-Model).

Formulas, data files and caveats: [METHODOLOGY.md](METHODOLOGY.md)
