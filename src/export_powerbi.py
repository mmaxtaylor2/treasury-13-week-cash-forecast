"""Write the Power BI tables and the README chart from data/forecast_output.csv.

Run after src/forecast.py.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "data"
terms = pd.read_csv(D / "facility_and_covenants.csv").set_index("item").value.astype(float)
fc = pd.read_csv(D / "forecast_output.csv")
SHOW = ["Base case", "Customers pay 2 weeks late", "Pay 2 weeks late + $8M earnout in week 8",
        "Severe: slip 25% + $8M earnout in week 8"]

# Weekly path, plus the lender minimum as its own series so it draws as a line
paths = fc[["scenario", "week", "liquidity", "ending_cash", "revolver_drawn", "net_leverage", "all_covenants_ok"]].copy()
paths["passes_lender_tests"] = paths.pop("all_covenants_ok").map({True: "Yes", False: "No"})
floor = pd.DataFrame({"scenario": "Lender minimum", "week": range(1, 14), "liquidity": terms.min_liquidity})
pd.concat([paths, floor]).to_csv(D / "pbi_weekly.csv", index=False)

summary = (fc.groupby("scenario", sort=False)
             .agg(lowest_liquidity=("liquidity", "min"), peak_revolver=("revolver_drawn", "max"),
                  peak_net_leverage=("net_leverage", "max"),
                  weeks_failing=("all_covenants_ok", lambda s: int((~s).sum())))
             .reset_index())
summary["headroom_vs_minimum"] = summary.lowest_liquidity - terms.min_liquidity
summary["sort"] = range(1, len(summary) + 1)
summary.to_csv(D / "pbi_scenarios.csv", index=False)

banks = pd.read_csv(D / "bank_balances.csv")
fx = pd.read_csv(D / "fx_rates.csv").set_index("currency").usd_per_unit
banks["balance_usd"] = banks.balance_local * banks.currency.map(fx)
banks.to_csv(D / "pbi_banks.csv", index=False)

# README chart
NAVY, RED, GREY, ORANGE = "#1F3A5F", "#C0392B", "#8A99A8", "#E07B39"
plt.rcParams.update({"font.size": 16, "axes.spines.top": False, "axes.spines.right": False, "axes.titleweight": "bold",
                     "axes.titlesize": 19, "axes.titlelocation": "left", "text.color": NAVY, "axes.labelcolor": NAVY,
                     "xtick.color": NAVY, "ytick.color": NAVY})
fig, ax = plt.subplots(figsize=(15, 6.6))
for name, color, lw in zip(SHOW, [NAVY, GREY, ORANGE, RED], [3, 3, 3, 3]):
    g = fc[fc.scenario == name]
    ax.plot(g.week, g.liquidity / 1e6, color=color, lw=lw, label={"Severe: slip 25% + $8M earnout in week 8": "Collections 25% short + $8M earnout in week 8"}.get(name, name))
ax.axhline(terms.min_liquidity / 1e6, color=RED, ls="--", lw=1.8)
ax.text(13.1, terms.min_liquidity / 1e6, "Lender minimum\n$10M", va="center", fontsize=14, color=RED)
sev = fc[(fc.scenario == SHOW[3]) & (~fc.all_covenants_ok)]
ax.scatter(sev.week, sev.liquidity / 1e6, color=RED, s=90, zorder=3)
ax.set_xticks(range(1, 14)); ax.set_xlabel("Week"); ax.set_ylabel("Liquidity ($M)")
ax.set_title("Late payments alone are fine; add an early earnout and cash nears the lender minimum")
ax.legend(frameon=False, fontsize=14, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2)
fig.savefig(ROOT / "assets" / "liquidity_by_scenario.svg", bbox_inches="tight")
fig.savefig(ROOT / "assets" / "liquidity_by_scenario.png", dpi=170, bbox_inches="tight")
print(summary.round(2).to_string(index=False))
