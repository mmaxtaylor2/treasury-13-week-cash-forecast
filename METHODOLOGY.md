# 13-Week Cash Forecast: Methodology

The full write-up behind the [README](README.md): framework, assumptions, outputs and screenshots.

## Business Question

> Do we have enough liquidity to get through the next quarter, and which shock would push us below the lender's limits?

## What the Model Does

1. **Consolidates cash.** Bank balances are pulled across accounts and currencies, and EUR and GBP are converted to USD (`data/bank_balances.csv`, `data/fx_rates.csv`).
2. **Rolls cash weekly.** Each week, receipts (customer collections) are netted against disbursements (payroll, vendors, rent, taxes, capex, the earnout) (`data/weekly_cash_flows.csv`).
3. **Runs the revolver automatically.** If cash would fall below the $5M operating floor, the model draws on the revolver. Excess cash repays it. Interest accrues weekly at SOFR + 275 bps.
4. **Tests the lender limits every week:**
   - Net leverage = (term loan + revolver − cash) / LTM EBITDA, max **4.0x**
   - Interest coverage = LTM EBITDA / LTM interest, min **2.5x**
   - Liquidity = cash + undrawn revolver, min **$10M**
5. **Stress tests.** The same engine runs four scenarios: base, collections slip, stress and severe.

## Scenario Results

| Scenario | Min liquidity | Peak revolver draw | Lender limits |
|---|---|---|---|
| Base case | $25.7M | $4.3M | All pass |
| Collections slip 20% | $18.4M | $11.6M | All pass |
| Stress: slip 20% + $8M earnout in week 8 | $10.4M | $19.6M | All pass, $0.4M of headroom |
| Severe: slip 25% + $8M earnout in week 8 | $8.5M | $21.5M | **Liquidity breach in weeks 11 and 13** |
| Customers pay 2 weeks late | $19.8M | $10.2M | All pass |
| Pay 2 weeks late + $8M earnout in week 8 | $11.8M | $18.2M | All pass, $1.8M of headroom |

"Pay 2 weeks late" shifts every week's collections two weeks later, so weeks 1 and 2 collect nothing and the last two weeks of invoices ($5.95M) land after the forecast window.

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

In the app, move the collections haircut and the surprise outflow sliders. The app shows the liquidity path, the revolver balance and the first week any lender limit breaks.

## Project Structure

```
data/
  bank_balances.csv            accounts by bank and currency
  fx_rates.csv                 EUR and GBP to USD
  weekly_cash_flows.csv        13 weeks of receipts and disbursements
  facility_and_covenants.csv   revolver terms, SOFR, lender limit thresholds
  forecast_output.csv          model output for all four scenarios
src/forecast.py                forecast and lender-limit engine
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
