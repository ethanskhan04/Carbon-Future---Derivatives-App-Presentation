# EU Carbon Desk — EUA Futures Hedging & Abatement Simulator

MSF 8615 Derivatives, Fall 2026 · Team: <names>

**Live app:** <Streamlit link, once deployed>

## Project objective: explain and verify
The team can explain what the app computes, why the method fits the question, and how each
displayed number was verified, and every member presents part of the group demo. You are responsible for the output, whoever or whatever wrote the code.

Deliverables that show it: tests against independent numbers (`tests/`) and `AI_LOG.md` (AI use,
the critic's review, examiner practice), scored against `RUBRIC.md`.

## Files in this repo
| File | Who uses it | What it is for |
|---|---|---|
| `README.md` | You | This page: the question, data, method, checks, limitations and team |
| `AI_LOG.md` | You | How you used AI, the critic's findings and your fixes, and examiner practice |
| `RUBRIC.md` | You read it | How the app is graded |
| `AGENTS.md` | The agent | Standing rules it reads every session. Add a rule when it repeats a mistake |
| `PLAN.md` | The agent | Notes on the current task, so a new session can pick up where the last one stopped |
| `app.py`, `eua.py`, `pricing.py`, `tests/`, `data/` | Code | The carbon dashboard, formulas (plus original option-pricing example), checks, and any dated data files |
| `docs/` | You, when needed | Guides: your laptop setup, setting up your agent, how Streamlit works, git as a team |

To read a `.md` file with its formatting: on github.com, click it. In a Codespace, right-click it
and choose **Open Preview** (Ctrl+Shift+V).

## The question
How can an EU ETS-regulated company plan its future EUA purchase costs using **long EUA futures**, and when should it **reduce emissions** rather than **buy allowances**? This educational dashboard lets users adjust a company's emissions, carbon prices, hedge ratio and abatement costs to see the trade-offs.

## Inputs and outputs
- **Market inputs (all hypothetical):** EUA spot price (€/tCO₂e), annual continuously compounded funding rate (%), optional carry benefit (%), maturity (months), theoretical price or user-assumed futures quote (€/tCO₂e).
- **Company inputs (all hypothetical):** tonnes of emissions, reduction capacity and planned cuts (%), hedge target (%), and contract rounding (floor/nearest/ceil).
- **Abatement inputs (all hypothetical):** marginal reduction cost of the first and last feasible tonne (€/tCO₂e), plus low/base/high future spot scenarios.
- **Outputs:** transparent futures forward curve and estimate, whole ICE contracts bought **long**, volume actually hedged, futures gain/loss, gross and net EUA purchase costs, a marginal abatement cost chart, cost-minimizing reduction, scenario table and CSV download.
- **User interpretation:** futures manage the **price** risk of future purchases; abatement reduces the **quantity** that the company needs to cover.

## Data
**No market data is embedded or fetched.** Starting values (for example, spot €75/t, a 3% funding rate, and 80,000 t of emissions) are **clearly labeled hypothetical scenario assumptions**. Users can replace them with their own values. Scenario CSVs are computed locally from the entered assumptions and are not market-price histories.

| File in `data/` | Source | Date and time saved | Terms of use: can it be public? |
|---|---|---|---|
| No snapshots yet | N/A — illustrative user inputs only | N/A | N/A |

**Verified market specification (not a quote):** [ICE Endex EUA Futures, contract specifications](https://www.ice.com/products/197/EUA-Futures/specs), accessed 2026-10-26: the standard contract covers **1,000 EUAs**, each one tonne of CO₂e, prices quoted in EUR per tonne; futures are **physically delivered**. The [ESMA 2024 Carbon Markets Report](https://www.esma.europa.eu/sites/default/files/2024-10/ESMA50-43599798-10379_Carbon_markets_report_2024.pdf) describes financing as a primary component of EUA futures carry; historical quotes and actual carry are not reproduced here.

- Save market data as dated files, for example `cboe_spx-options_2026-10-20.csv`, and show the date
  on screen.
- Licensed data (Bloomberg, FactSet, Risk.net, WRDS, ...) does not go into a public repo or into AI
  tools. Keep it in `data/licensed/` (ignored by git) and run your code on it yourself.
- Hypothetical inputs and stress scenarios are fine. Label them as such.

## Method
Calculations live in `eua.py` (pure Python; no Streamlit) and are called by `app.py`.

1. **Futures pricing (EUR/EUA):** `F(0,T) = S(0) × exp[(r − y) × T]`, where `S(0)` is assumed current spot (EUR/EUA), `r` is the *continuously compounded annual* funding rate (decimal), `y` is optional annual carry benefit (decimal), and `T = months/12` years. Use `y=0` for the introductory financing-only case. A *modeled* future value is not a forecast or observed executable quote. The forward-curve chart holds `r` and `y` constant across maturities. The user may instead enter a hypothetical futures quote for the hedge.
2. **Hedge size (ICE lots):** `lots = floor[(planned remaining tonnes × desired hedge fraction) / 1,000]` by default. Nearest or ceiling rounding may also be chosen. Each lot is 1,000 EUAs and a company that will purchase allowances later is **long** futures. Actual coverage is `lots × 1,000 / planned remaining tonnes`; whole-lot rounding means the actual ratio can differ from the target.
3. **Future cost and futures P&L (EUR):** `unhedged purchase = Q × S(T)`; `long futures P&L = lots × 1,000 × [F(T) − F(0)]`; `hedged purchase = unhedged purchase − P&L`. A simplifying **zero terminal basis** assumption uses `F(T)=S(T)` and expresses physical-delivery futures in cash-equivalent cost/P&L terms. This is *not* a daily settlement, margin cash-flow, or delivery accounting model.
4. **Cut vs. buy (EUR/tCO₂e and EUR):** marginal abatement cost rises linearly as `MAC(x) = a + (b − a) × x / A`, for a maximum feasible cut `A`; total reduction expense equals its integral, `a×x + (b−a)×x²/(2A)`. A company minimizes `abatement expense + [baseline emissions − x] × assumed future EUA spot`, subject to `0 ≤ x ≤ A`. The optimal reduction equals the clipped solution of `MAC(x) = future EUA price`, with flat-cost and zero-capacity edge cases handled.
5. **Combined strategy:** the hedge is sized against **planned** cuts, and then kept fixed across spot-price scenarios; the program's physical abatement cost is added to the net allowance bill. If the plan changes materially, the hedge must be resized to avoid excess exposure.

Useful public references: [ICE EUA futures specification](https://www.ice.com/products/197/EUA-Futures/specs) (contract and physical delivery); [ESMA, *Carbon Markets Report 2024*](https://www.esma.europa.eu/sites/default/files/2024-10/ESMA50-43599798-10379_Carbon_markets_report_2024.pdf) (cost-of-carry context). The pricing relation is the basic commodity forwards cost-of-carry framework covered by introductory derivatives courses.

## Tests
Run `pytest` from the repository root. Checks are deterministic and do not require live feeds.
- `tests/test_eua.py`: ICE 1,000-EUA contract specification, expiry and flat-carry pricing identities, discounting identity, monotonic sensitivities, three whole-lot rounding modes, a fully hedged purchase-cost identity, zero-hedge and partial-hedge accounting, basis sensitivity, abatement integration checked by an independent trapezoid method, optimal cut checked against a brute-force grid search, and invalid-input cases.
- `tests/test_pricing.py`: original template's Black–Scholes call and put checks against the documented Hull example and put-call parity (retained rather than deleted).

**Status (2026-10-26):** `python -m pytest -q` → **23 passed**. This tests the computational core and identities, not exchange execution, real quotes or broker margining.

The agent skill in `.agents/skills/check-the-numbers/` tells coding agents how to add checks like these.

## How to run
First make your own repository: on the template's page, **Use this template → Create a new
repository** (one per team). Don't open a Codespace on the template itself: when you commit there,
GitHub quietly turns your work into a public fork of the template, and "Open in a codespace" from
the template button keeps your work only inside that codespace until you publish it.

In a GitHub Codespace (at home), or in VS Code on your laptop (works on campus too; first follow
`docs/local-setup.md`):
```
pip install -r requirements.txt
pytest
streamlit run app.py
```
New to Streamlit? `docs/streamlit.md` explains how an app works (the script reruns from top to
bottom on every click), with caching, layout and deployment.

## Limitations
- **Not an exchange-connected app:** no real-time or historical market quotes, transaction costs, liquidity, bid–ask quotes, official compliance calculations, risk premium estimation, or investment advice.
- **Simplified futures cash flows:** actual ICE EUA futures are physically delivered; this simulation presents equivalent expiry economics and omits daily variation-margin flows, initial margin, funding and delivery logistics. With 1,000-EUA lots, a small company may not be able to hedge its full exposure without overshooting.
- **Basis and timing risk:** assumes the future price at hedge closeout converges to the EUA compliance purchase price on the same date; real mismatch in time or index can impair the hedge.
- **Physical abatement costs:** assumes continuous marginal costs, no fixed costs, instantaneous and feasible technology. No allowance allocations, banking schedule, timing differences, uncertain actual emissions, or changing policy regime are included.
- **Model is not a forecast:** the cost-of-carry calculation, optional carry benefit, scenarios and emissions are assumptions, not observed market conditions.

## AI use
<Short summary. Details in `AI_LOG.md`.>

## Working with agents
Set up the agent you want with `docs/agent-setup.md`: GitHub Copilot (free for students), Antigravity
CLI, Codex or Claude Code. All of them read `AGENTS.md`. Use each tool's built-in plan mode to plan
a step. Two review helpers live in `.github/agents/`:
- `critic`: adversarial review in a new session; cannot edit files; findings go in `AI_LOG.md`
- `examiner`: asks practice questions for the group demo and scores them against `RUBRIC.md`

In Copilot, pick them from the agent menu. In other tools, start a new session and ask the agent
to read the file and follow it (`docs/agent-setup.md` has the prompt).

## Working as a team
See `docs/git-and-teamwork.md`: pull before you start, one owner per file, push daily, and what to do when git
reports a merge conflict.

## Team contributions
| Name | Main contributions |
|---|---|
| | |

## Team size and your own commit
Teams have **3-5 students**. One member creates the repository and invites the other **2-4**.
Every member makes **at least one commit under their own GitHub account** that adds something the
project needs: a formula, a test, a data file and its notes, part of the README, or rows in
`AI_LOG.md`. You decide what; an empty or placeholder file does not count. That commit is worth
**5 points per student** (all or nothing). Check the history together, and never share accounts.
The other **95 points are shared** by the team, and every member presents part of the group
presentation and demo.

