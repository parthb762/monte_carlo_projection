#super projection.py - deterministic single path projection (v0)

import random
import math
import pandas as pd

# Inputs
current_age = 25
retirement_age = 67
balance = 30_000
salary = 70_000
salary_sacrifice = 0

# Assumptions
SG_RATE = 0.12
CONTRIB_TAX = 0.15
CONCESSIONAL_CAP = 32_500
MAX_BASE = 270_830

# Return assumptions based off of S&P500
DATA_URL = "https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv"

def calibrate_returns(start_year=1950):
    df = pd.read_csv(DATA_URL)                  # ingest csv
    df["Date"] = pd.to_datetime(df["Date"])     # parse the dates
    df = df[["Date","SP500"]].dropna()          # keep what we need, drop gaps
    df["Year"] = df["Date"].dt.year
    annual_price = df.groupby("Year")["SP500"].last()   # transform: one price by year
    annual_returns = annual_price.pct_change().dropna() # transform: year-over-year return
    annual_returns = annual_returns[annual_returns.index >= start_year]
    return annual_returns.mean(), annual_returns.std()  # derive: the two parameters

EQUITY_MEAN, EQUITY_VOLATILITY = calibrate_returns(1950) # from real data
BOND_MEAN, BOND_VOLATILITY = 0.04,0.07  # assumption for now
CORRELATION = 0.1                       # how much equities and bonds move together

equity_weight = 0.70
bond_weight = 1 - equity_weight

# portfolio mean: just the weighted average 
RETURN_MEAN = equity_weight * EQUITY_MEAN + bond_weight * BOND_MEAN

RETURN_VOLATILITY = math.sqrt(
    (equity_weight*EQUITY_VOLATILITY)**2
    + (bond_weight * BOND_VOLATILITY)**2
    + 2*equity_weight*bond_weight*CORRELATION*EQUITY_VOLATILITY*BOND_VOLATILITY
)
print(f"{int(equity_weight*100)}/{int(bond_weight*100)} blend: mean {RETURN_MEAN:.1%}, vol {RETURN_VOLATILITY:.1%}\n")

mu_log = math.log(1 + RETURN_MEAN) - RETURN_VOLATILITY**2/2
wage_growth = 0.035
cpi = 0.025
admin_fee_fixed = 70
admin_fee_pct = 0.007

#loop; one pass per year
years = retirement_age - current_age


def project_once():
    balance = 30_000 # reset to starting values
    salary = 70_000
    for year in range(years):
        sg = min(salary, MAX_BASE) * SG_RATE
        concessional = min(sg + salary_sacrifice, CONCESSIONAL_CAP)
        balance += concessional * (1 - CONTRIB_TAX) # add contributions after tax
        growth = math.exp(random.gauss(mu_log, RETURN_VOLATILITY)) # always positive
        balance *= growth
        balance -= admin_fee_fixed # admin flat fee
        balance *= (1 - admin_fee_pct) # percentage fee
        salary *= (1 + wage_growth)
    # convert to present value
    real_balance = balance / (1 + cpi) ** years
    return real_balance

random.seed(42) # reproducible randomness

# runs 10_000 projections
results = []
for i in range(10_000):
    results.append(project_once())

results.sort() # sorts from smallest to largest

def percentile(sorted_values, p):
    index = int(len(sorted_values) * p)
    return sorted_values[index]

print(f"Ran {len(results):,} simulations\n")
print(f"Unlucky  (10th pct): ${percentile(results, 0.10):,.0f}")
print(f"Median   (50th pct): ${percentile(results, 0.50):,.0f}")
print(f"Lucky    (90th pct): ${percentile(results, 0.90):,.0f}")

# headline number (chance of reaching target)
target = 500_000
count = 0
for r in results:
    if r >= target:
        count += 1
print(f"\nChance of reaching ${target:,}: {count / len(results):.0%}")