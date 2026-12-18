# 13-Week Cash Forecast & Debt Covenant Tracker

**[Live app](https://treasury-13-week-cash-forecast.streamlit.app/)**: try your own stress test in the browser.

A treasury model that rolls a company's cash forward 13 weeks. It draws or repays a revolver to hold a minimum cash floor and flags any week that would break a debt covenant. It has four stress scenarios and a Streamlit app where you can push collections and a surprise outflow to find the breaking point.

![13-week liquidity vs covenant](assets/liquidity_vs_covenant.svg)

## At a Glance

- **Opening position:** $12.1M of cash across 5 bank accounts (USD, EUR and GBP, converted at spot), with $8M drawn on a $25M revolver.
- **Base case:** liquidity never drops below $25.7M, and the revolver is mostly paid down by week 2.
- **Collections slip 20%:** the revolver peaks at $11.6M drawn, but every covenant still holds.
- **Stress (slip 20% plus an $8M earnout pulled into week 8):** liquidity bottoms out at $10.4M, just above the $10M floor.
- **Severe (slip 25% plus the earnout):** liquidity falls to $8.5M and **breaches the minimum liquidity covenant in weeks 11 and 13**, so treasury would need to act by about week 7.
- **The takeaway:** the business can absorb weak collections *or* an early earnout, but not both. The earnout timing is the item worth negotiating.

## Business Question

> Do we have enough liquidity to get through the next quarter, and which shock would push us into a covenant breach?

## What the Model Does

1. **Consolidates cash.** Bank balances are pulled across accounts and currencies, and EUR and GBP are converted to USD (`data/bank_balances.csv`, `data/fx_rates.csv`).
2. **Rolls cash weekly.** Each week, receipts (customer collections) are netted against disbursements (payroll, vendors, rent, taxes, capex, the earnout) (`data/weekly_cash_flows.csv`).
3. **Runs the revolver automatically.** If cash would fall below the $5M operating floor, the model draws on the revolver. Excess cash repays it. Interest accrues weekly at SOFR + 275 bps.
4. **Tests covenants every week:**
   - Net leverage = (term loan + revolver − cash) / LTM EBITDA, max **4.0x**
   - Interest coverage = LTM EBITDA / LTM interest, min **2.5x**
   - Liquidity = cash + undrawn revolver, min **$10M**
5. **Stress tests.** The same engine runs four scenarios: base, collections slip, stress and severe.

## Scenario Results

| Scenario | Min liquidity | Peak revolver draw | Covenant status |
|---|---|---|---|
| Base case | $25.7M | $4.3M | All pass |
| Collections slip 20% | $18.4M | $11.6M | All pass |
| Stress: slip 20% + $8M earnout in week 8 | $10.4M | $19.6M | All pass, $0.4M of headroom |
| Severe: slip 25% + $8M earnout in week 8 | $8.5M | $21.5M | **Liquidity breach in weeks 11 and 13** |

## Data

| Input | Source |
|---|---|
| SOFR (4.00%) | **Real.** 30-day average SOFR from FRED, December 17, 2026 |
| Bank balances, weekly flows, facility terms, EBITDA | **Simulated** mid-market company, sized to look like a real $25M revolver credit agreement |

## Run It

```bash
pip install -r requirements.txt
python src/forecast.py        # writes data/forecast_output.csv
streamlit run app.py          # interactive stress test
```

In the app, move the collections haircut and the surprise outflow sliders. The app shows the liquidity path, the revolver balance and the first week any covenant breaks.

## Project Structure

```
data/
  bank_balances.csv            accounts by bank and currency
  fx_rates.csv                 EUR and GBP to USD
  weekly_cash_flows.csv        13 weeks of receipts and disbursements
  facility_and_covenants.csv   revolver terms, SOFR, covenant thresholds
  forecast_output.csv          model output for all four scenarios
src/forecast.py                forecast and covenant engine
app.py                         Streamlit stress-test app
assets/                        charts
```

## Background

This repo combines three of my earlier treasury projects into one workflow:

- [Corporate-Treasury-Command-Dashboard](https://github.com/mmaxtaylor2/Corporate-Treasury-Command-Dashboard): cash position and investment ladder
- [Liquidity-Management-System](https://github.com/mmaxtaylor2/Liquidity-Management-System): 13-week cash view
- [Revolving-Credit-Facility](https://github.com/mmaxtaylor2/Revolving-Credit-Facility---Interest-Rate-Exposure-Model): revolver draw and interest mechanics

Here they run as a single forecast, so a cash shortfall flows straight through to revolver usage and covenant tests, the way a treasury team actually looks at it.

## Caveats

- LTM EBITDA and interest are held flat over the 13 weeks. A real covenant test would roll the trailing window quarterly.
- Revolver interest uses a flat SOFR rate with no forward curve.
- Company data is simulated, so read the results as a demonstration of the method, not as a view on any real company.
