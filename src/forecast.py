"""
13-week cash forecast with revolver automation and covenant tracking.

Merges three earlier projects (Corporate Treasury Command Dashboard,
Liquidity Management System, Revolving Credit Facility model) into one
weekly treasury workflow:
  1. Opening cash by bank, converted to USD
  2. Weekly receipts and disbursements by category
  3. Revolver draws/repayments to hold a minimum cash balance, with weekly interest
  4. Covenant tests (net leverage, interest coverage, liquidity) every week
"""
import pandas as pd

D = "data/"


def load_inputs(path=D):
    banks = pd.read_csv(path + "bank_balances.csv")
    fx = pd.read_csv(path + "fx_rates.csv").set_index("currency").usd_per_unit
    flows = pd.read_csv(path + "weekly_cash_flows.csv")
    terms = pd.read_csv(path + "facility_and_covenants.csv").set_index("item").value.astype(float)
    banks["balance_usd"] = banks.balance_local * banks.currency.map(fx)
    return banks, flows, terms


def run_forecast(banks, flows, terms, collections_haircut=0.0, extra_outflow_week=None, extra_outflow=0.0,
                 collections_delay_weeks=0):
    if collections_delay_weeks:
        # Customers start paying N weeks late: each week receives what was due N weeks earlier
        flows = flows.copy()
        flows["customer_collections"] = flows.customer_collections.shift(collections_delay_weeks, fill_value=0)
    cash = banks.balance_usd.sum()
    drawn = terms.revolver_drawn_opening
    rate = terms.sofr + terms.revolver_spread
    rows = []
    for _, f in flows.iterrows():
        receipts = f.customer_collections * (1 - collections_haircut)
        disb = f.drop(["week", "customer_collections"]).sum()
        if extra_outflow_week is not None and f.week == extra_outflow_week:
            disb -= extra_outflow
        interest = drawn * rate / 52
        pre = cash + receipts + disb - interest
        draw = repay = 0.0
        if pre < terms.minimum_cash:
            draw = min(terms.minimum_cash - pre, terms.revolver_limit - drawn)
        elif drawn > 0:
            repay = min(pre - terms.minimum_cash, drawn)
        drawn += draw - repay
        cash = pre + draw - repay
        total_debt = drawn + terms.term_loan_balance
        rows.append({
            "week": int(f.week), "receipts": receipts, "disbursements": disb, "revolver_interest": -interest,
            "net_flow": receipts + disb - interest, "draw": draw, "repay": -repay,
            "ending_cash": cash, "revolver_drawn": drawn,
            "liquidity": cash + terms.revolver_limit - drawn,
            "net_leverage": (total_debt - cash) / terms.ltm_ebitda,
            "interest_coverage": terms.ltm_ebitda / terms.ltm_interest_expense,
        })
    df = pd.DataFrame(rows)
    df["leverage_ok"] = df.net_leverage <= terms.max_net_leverage
    df["coverage_ok"] = df.interest_coverage >= terms.min_interest_coverage
    df["liquidity_ok"] = df.liquidity >= terms.min_liquidity
    df["all_covenants_ok"] = df[["leverage_ok", "coverage_ok", "liquidity_ok"]].all(axis=1)
    return df


SCENARIOS = {
    "Base case": {},
    "Collections slip 20%": {"collections_haircut": 0.20},
    "Stress: slip 20% + $8M earnout pulled into week 8": {"collections_haircut": 0.20, "extra_outflow_week": 8, "extra_outflow": 8_000_000},
    "Severe: slip 25% + $8M earnout in week 8": {"collections_haircut": 0.25, "extra_outflow_week": 8, "extra_outflow": 8_000_000},
    "Customers pay 2 weeks late": {"collections_delay_weeks": 2},
    "Pay 2 weeks late + $8M earnout in week 8": {"collections_delay_weeks": 2, "extra_outflow_week": 8, "extra_outflow": 8_000_000},
}


if __name__ == "__main__":
    banks, flows, terms = load_inputs()
    print(f"Opening cash (USD): {banks.balance_usd.sum():,.0f}")
    out = []
    for name, kw in SCENARIOS.items():
        df = run_forecast(banks, flows, terms, **kw).assign(scenario=name)
        out.append(df)
        w = df.iloc[-1]
        print(f"{name}: week-13 cash {w.ending_cash:,.0f} | revolver {w.revolver_drawn:,.0f} | "
              f"min liquidity {df.liquidity.min():,.0f} | peak leverage {df.net_leverage.max():.2f}x | "
              f"breach weeks {int((~df.all_covenants_ok).sum())}")
    pd.concat(out).round(2).to_csv("data/forecast_output.csv", index=False)
