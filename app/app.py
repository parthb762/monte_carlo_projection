import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import random, math

DATA_URL = "https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv"

@st.cache_data # downloads & computes once, then reuses instead of re-fetching every slider move

def calibrate_returns(start_year=1950):
    df = pd.read_csv(DATA_URL)
    df["Date"] = pd.to_datetime(df["Date"])
    df = df[["Date", "SP500"]].dropna()
    df["Year"] = df["Date"].dt.year
    annual_price = df.groupby("Year")["SP500"].last()
    annual_returns = annual_price.pct_change().dropna()
    annual_returns = annual_returns[annual_returns.index >= start_year]
    return annual_returns.mean(), annual_returns.std()

SG_RATE=0.12; CONTRIB_TAX=0.15; CONCESSIONAL_CAP=32_500; MAX_BASE=270_830
WAGE_GROWTH=0.035; CPI=0.025; ADMIN_FEE_FIXED=70; ADMIN_FEE_PCT=0.007
BOND_MEAN=0.04; BOND_VOL=0.07; CORRELATION=0.1

def run_simulation(current_age, retirement_age, balance0, salary0,salary_sacrifice, equity_weight, n_sims=10_000):
    equity_mean, equity_vol = calibrate_returns(1950)
    bond_weight = 1 - equity_weight
    return_mean = equity_weight*equity_mean + bond_weight*BOND_MEAN
    return_vol = math.sqrt((equity_weight*equity_vol)**2 + (bond_weight*BOND_VOL)**2
                           + 2*equity_weight*bond_weight*CORRELATION*equity_vol*BOND_VOL)
    mu_log = math.log(1+return_mean) - return_vol**2/2
    years = retirement_age - current_age
    random.seed(42)
    results = []
    for _ in range(n_sims):
        balance, salary = balance0, salary0
        for _ in range(years):
            sg = min(salary, MAX_BASE)*SG_RATE
            concessional = min(sg + salary_sacrifice, CONCESSIONAL_CAP)
            balance += concessional*(1-CONTRIB_TAX)
            balance *= math.exp(random.gauss(mu_log, return_vol))
            balance -= ADMIN_FEE_FIXED
            balance *= (1-ADMIN_FEE_PCT)
            salary *= (1+WAGE_GROWTH)
        results.append(balance/(1+CPI)**years)
    results.sort()
    return results, return_mean, return_vol

def percentile(sv, p): return sv[int(len(sv)*p)]

#   UI
st.title("Australian Super Projection")
st.caption("Stochastic simulation based on market data")

c1, c2 = st.columns(2)
with c1:
    current_age = st.slider("Current age", 18, 65, 25)
    retirement_age = st.slider("Retirement age", 55, 75, 67)
    salary = st.number_input("Annual salary ($)", 0, 500_000, 70_000, step=5_000)
with c2:
    balance = st.number_input("Current super balance ($)", 0, 2_000_000, 30_000, step=5_000)
    salary_sacrifice = st.number_input("Extra yearly contribution ($)", 0, 30_000, 0, step=1_000)
    equity_weight = st.slider("Equity allocation (%)", 0, 100, 70) / 100

target = st.number_input("Retirement target ($)", 0, 5_000_000, 500_000, step=50_000)

results, return_mean, return_vol = run_simulation(
    current_age, retirement_age, balance, salary, salary_sacrifice, equity_weight)

st.subheader("Projected balance at retirement (today's dollars)")
m1, m2, m3 = st.columns(3)
m1.metric("Unlucky (10th)", f"${percentile(results,0.10):,.0f}")
m2.metric("Median (50th)",  f"${percentile(results,0.50):,.0f}")
m3.metric("Lucky (90th)",   f"${percentile(results,0.90):,.0f}")

chance = sum(1 for r in results if r >= target)/len(results)
st.metric(f"Chance of reaching ${target:,.0f}", f"{chance:.0%}")
st.caption(f"Portfolio: {int(equity_weight*100)}% equities / {int((1-equity_weight)*100)}% bonds "
           f"— mean {return_mean:.1%}, volatility {return_vol:.1%}")

fig, ax = plt.subplots()
ax.hist(results, bins=40, color="#4C78A8")
ax.axvline(percentile(results,0.50), color="black", linestyle="--", label="Median")
ax.axvline(target, color="green", linestyle="-", label="Target")
ax.set_xlabel("Final balance (today's $)"); ax.set_ylabel("Number of simulations"); ax.legend()
st.pyplot(fig)