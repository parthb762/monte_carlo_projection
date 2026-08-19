# Australian Super Projection

A stochastic (Monte Carlo) retirement projection tool for Australian superannuation, calibrated on real historical market data and modelled with proper super mechanics — contribution caps, contributions tax, fees, diversification, and inflation.

Instead of the single headline figure most super calculators give you ("you'll have $X"), this tool runs thousands of simulated market histories and reports the **range** of outcomes and the **probability** of hitting a target — a more honest answer to an inherently uncertain question.

**🔗 Live demo:** https://montecarloprojection.streamlit.app/

<!-- TODO: add a screenshot. Take one of the running app, save it as docs/screenshot.png in the repo, then uncomment the line below. A screenshot near the top dramatically increases how many people engage with a repo. -->
<!-- ![App screenshot](docs/screenshot.png) -->

---

## What it does

- Projects a super balance from the current age to retirement, year by year.
- Models investment returns as a **random variable**, not a fixed rate — running 10,000 simulated futures.
- Reports the outcome **distribution** (10th / 50th / 90th percentile) and the **probability of reaching a user-defined target**.
- Lets the user adjust age, salary, balance, extra contributions, and asset allocation through an interactive web interface, with results and a distribution chart updating live.

## Methodology

The model is a year-by-year projection wrapped in a Monte Carlo loop. Each simulated year:

1. **Contributions.** Employer Superannuation Guarantee (12% of salary, up to the maximum contribution base) plus any voluntary salary sacrifice, capped at the annual concessional contributions cap, then taxed at the 15% contributions rate.
2. **Investment return.** A return is *drawn from a distribution* (see below) and applied to the balance.
3. **Fees.** A fixed annual administration fee and a percentage-of-balance fee are deducted.
4. **Salary growth.** Salary grows at an assumed wage-growth rate, so contributions rise over a career.

After the final year, the balance is **deflated to today's dollars** using an assumed CPI, so every figure is expressed in present-day purchasing power rather than misleadingly large nominal dollars.

### Returns are modelled as lognormal

Annual returns are drawn as **lognormal** growth factors rather than from a symmetric normal distribution. This has two advantages: a growth factor is always positive (a fund can lose value but never fall below zero), and it correctly reflects the right-skew that arises when returns compound multiplicatively over decades.

A **volatility-drag adjustment** is applied to the log-mean (`μ_log = ln(1 + mean) − ½·vol²`) so that adding volatility does not silently inflate the arithmetic mean return above its target. This is the same idea as the gap between arithmetic and geometric mean returns.

### Return assumptions are calibrated from real data

The equity return mean and volatility are **calibrated from ~75 years of S&P 500 annual returns** (from 1950), rather than hard-coded. The data pipeline ingests the historical price series, cleans it, converts prices to annual returns, and derives the mean and standard deviation — the parameters that then drive the simulation.

### Diversification is modelled explicitly

The portfolio is treated as a blend of equities and bonds. The portfolio **return** is the weighted average of the two assets' returns, but the portfolio **volatility** uses the full variance formula including the equity–bond **correlation**:

```
vol_portfolio = √( (wₑ·σₑ)² + (w_b·σ_b)² + 2·wₑ·w_b·ρ·σₑ·σ_b )
```

Because equities and bonds are not perfectly correlated, blended volatility comes out **below** the naive weighted average of the two volatilities — the diversification benefit. Adjusting the equity/bond weight in the UI shows the classic risk–return trade-off: more equities widen the range of outcomes (more upside, more risk); more bonds narrow it.

### Default parameters

| Parameter | Value | Source |
|---|---|---|
| Superannuation Guarantee rate | 12% | Legislated (2025–26 onward) |
| Contributions tax | 15% | ATO |
| Concessional contributions cap | $32,500 | ATO (2026–27) |
| Maximum contribution base | ~$270,830 | ATO (2026–27) |
| Equity return / volatility | Calibrated | S&P 500 annual returns, 1950– |
| Bond return / volatility | 4% / 7% | Assumption |
| Equity–bond correlation | 0.1 | Assumption |
| Default allocation | 70% equity / 30% bond | Default |
| Wage growth | 3.5% p.a. | Assumption |
| CPI (for real-dollar deflation) | 2.5% p.a. | Assumption |
| Admin fees | $70 fixed + 0.7% of balance | Assumption |
| Simulations | 10,000 (seeded) | — |

## Tech stack

- **Python**
- **pandas** — historical-data ingestion and the return-calibration pipeline
- **Streamlit** — interactive web interface and hosting
- **matplotlib** — outcome-distribution chart

## Run it locally

```bash
git clone https://github.com/parthb762/projection.git   # adjust if your repo name differs
cd projection
pip install -r requirements.txt
streamlit run app.py
```

## Assumptions & limitations

This model is deliberately transparent about where it simplifies:

- **Equity data is a price index** (S&P 500 excluding dividends), which *understates* true total returns by the historical dividend yield (~2–3% p.a.). A total-return or Australian accumulation-index series would be more appropriate.
- **Bond parameters are assumptions**, not yet calibrated from data as equities are.
- **The blend is collapsed to a single portfolio mean/volatility** fed to one lognormal process, rather than simulating equities and bonds as separate correlated paths each year. The latter (generalising to a covariance matrix across many assets) is a planned refinement.
- **Simplifications:** constant real wage growth, contributions applied at the start of each year, no decumulation/drawdown phase, no retirement-phase tax, no Division 293, no Age Pension interaction, no insurance premiums inside super, and no career breaks.
- Returns are assumed independent across years (no mean reversion or serial correlation).

## Roadmap

- Calibrate bond returns from a real fixed-income series.
- Incorporate dividends for a true total-return equity input.
- Simulate assets as correlated paths via a covariance matrix (multi-asset generalisation).
- Benchmark projected balances against the **ASFA Retirement Standard** (Comfortable / Modest).
- Add a retirement drawdown phase to project income, not just a lump sum.

## Disclaimer

This tool is a **general illustration only and does not constitute financial or retirement advice.** It is not provided under an Australian Financial Services Licence. Figures are modelled estimates based on the assumptions above and are not predictions. Consult a licensed financial adviser before making financial decisions.