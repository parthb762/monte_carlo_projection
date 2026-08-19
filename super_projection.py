#super projection.py - deterministic single path projection (v0)

import random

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
RETURN_MEAN = 0.065 # average return for a balanced option
RETURN_VOLATILITY = 0.085 # volatility (how much swing year to year)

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
        annual_return = random.gauss(RETURN_MEAN,RETURN_VOLATILITY) # the random draw each year
        balance *= (1 + annual_return) # grow with returns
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