# EU Carbon Desk — EUA Futures Hedging & Abatement Simulator

MSF 8615 Derivatives, Villanova University · Team: Sadie Barbera, Annie Nguyen, Ethan Khan

**Live app:** https://carbon-futures.streamlit.app/

If the link opens on a sleep screen, click "Yes, get this app back up!" and wait about a minute: Streamlit Community Cloud puts an app to sleep after 12 hours without a visit. Backup screenshots of the live app, taken on 2026-12-06 with the default inputs, are in [`docs/screenshots/`](docs/screenshots/).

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
| None (the folder holds only `.gitkeep`) | N/A — every input is hypothetical and typed by the user | N/A | N/A |

**Verified market specification (not a quote):** [ICE Endex EUA Futures, contract specifications](https://www.ice.com/products/197/EUA-Futures/specs), accessed 2026-10-26 and re-checked 2026-11-30: one lot is **1,000 EUAs**, each one tonne of CO₂e, prices are quoted in euros per tonne with a €0.01 tick, and the contract is **physically delivered**. The [ESMA 2024 Carbon Markets Report](https://www.esma.europa.eu/sites/default/files/2024-10/ESMA50-43599798-10379_Carbon_markets_report_2024.pdf) (section 3.1 and footnote 5) describes interest rates as the main component of EUA futures' cost of carry, with storage costs and convenience yield negligible; this is why the carry benefit `y` defaults to zero. Historical quotes and actual carry are not reproduced here.

- **Observed versus assumed:** the only observed facts are the ICE contract terms above. Every price, rate, emissions figure and abatement cost on screen is a scenario or assumption, and is labeled that way.
- **Licensed data:** none is used. `data/licensed/` and `data/private/` are ignored by git and nothing is stored there.
- **Secrets:** the app calls no external service, so there are no API keys or passwords in the code. `.gitignore` excludes `.streamlit/secrets.toml` and `.env`.
- **Public outputs:** the CSV download (`eua_hedging_hypothetical_scenarios.csv`) contains only the three-row scenario table computed from the inputs on screen.

## Method
Calculations live in `eua.py` (pure Python; no Streamlit) and are called by `app.py`.

1. **Futures pricing (EUR/EUA):** `F(0,T) = S(0) × exp[(r − y) × T]`, where `S(0)` is assumed current spot (EUR/EUA), `r` is the *continuously compounded annual* funding rate (decimal), `y` is optional annual carry benefit (decimal), and `T = months/12` years. Use `y=0` for the introductory financing-only case. A *modeled* future value is not a forecast or observed executable quote. The forward-curve chart holds `r` and `y` constant across maturities. The user may instead enter a hypothetical futures quote for the hedge.
2. **Hedge size (ICE lots):** `lots = floor[(planned remaining tonnes × desired hedge fraction) / 1,000]` by default. Nearest or ceiling rounding may also be chosen. Each lot is 1,000 EUAs and a company that will purchase allowances later is **long** futures. Actual coverage is `lots × 1,000 / planned remaining tonnes`; whole-lot rounding means the actual ratio can differ from the target.
3. **Future cost and futures P&L (EUR):** `unhedged purchase = Q × S(T)`; `long futures P&L = lots × 1,000 × [F(T) − F(0)]`; `hedged purchase = unhedged purchase − P&L`. A simplifying **zero terminal basis** assumption uses `F(T)=S(T)` and expresses physical-delivery futures in cash-equivalent cost/P&L terms. This is *not* a daily settlement, margin cash-flow, or delivery accounting model.
4. **Cut vs. buy (EUR/tCO₂e and EUR):** marginal abatement cost rises linearly as `MAC(x) = a + (b − a) × x / A`, for a maximum feasible cut `A`; total reduction expense equals its integral, `a×x + (b−a)×x²/(2A)`. A company minimizes `abatement expense + [baseline emissions − x] × assumed future EUA spot`, subject to `0 ≤ x ≤ A`. The optimal reduction equals the clipped solution of `MAC(x) = future EUA price`, with flat-cost and zero-capacity edge cases handled.
5. **Combined strategy:** the hedge is sized against **planned** cuts, and then kept fixed across spot-price scenarios; the program's physical abatement cost is added to the net allowance bill. If the plan changes materially, the hedge must be resized to avoid excess exposure.

**Textbook:** Hull, *Options, Futures, and Other Derivatives* (11th ed., course text). Item 1 is the cost-of-carry forward price from Ch. 5 (determination of forward and futures prices). Items 2 and 3 are the long hedge from Ch. 3 (hedging strategies using futures), including basis risk. Item 4 is not from Hull: it is the standard marginal-cost rule (cut while the next tonne costs less than an allowance).

Public references: [ICE EUA futures specification](https://www.ice.com/products/197/EUA-Futures/specs) (contract and physical delivery); [ESMA, *Carbon Markets Report 2024*](https://www.esma.europa.eu/sites/default/files/2024-10/ESMA50-43599798-10379_Carbon_markets_report_2024.pdf) (cost-of-carry context).

## Tests
Run `pytest` from the repository root. The 40 tests use fixed inputs and no live data, so they give the same result every run. GitHub Actions runs them on every push (`.github/workflows/tests.yml`).

| File | Tests | What it checks | Independent reference |
|---|---|---|---|
| `tests/test_hand_checks.py` | 3 | Futures price for the default inputs; lot counts | Hand calculations, written in the comments |
| `tests/test_displayed_numbers.py` | 9 | Each headline number on the default screen: lots, futures gain or loss and net EUA bill in all three scenarios, planned-cut cost, net carbon outlay, cost-minimizing cut and savings. Also nearest rounding and the allowance bill on remaining tonnes | Arithmetic written out step by step in the comments; no expected value comes from `eua.py` |
| `tests/test_eua.py` | 21 | ICE lot size; pricing identities (futures equals spot at expiry, flat curve when `r = y`, discounting back to spot, direction of sensitivities); rounding modes, including ceil at an exact lot count; unhedged tonnes and average cost per tonne; full-hedge lock-in; zero and partial hedge accounting; basis sensitivity; abatement cost against a trapezoid; optimal cut against a brute-force grid search; invalid inputs | ICE specification; no-arbitrage and accounting identities; a second numerical method |
| `tests/test_app_smoke.py` | 3 | The app starts without an error and the page shows the hand-checked headline numbers; warnings appear for out-of-order scenarios and for over-hedging | The same hand calculations, read from the rendered page |
| `tests/test_pricing.py` | 4 | The template's Black–Scholes example (kept; the app does not use it) | Hull Ch. 15 worked example; put-call parity |

**Status (2026-12-06):** `pytest -q` → **40 passed**.

**Planted-bug check (2026-11-30):** 15 deliberate bugs were put into `eua.py` one at a time (for example a flipped P&L sign, a 100-tonne lot, a missing ½ in the abatement area). The tests failed for all 15. Before `tests/test_eua.py` was restored and `tests/test_displayed_numbers.py` was added, they failed for only 4. Details are in `AI_LOG.md`.

**Tolerances:** lot counts and whole-number products are exact. Prices in €/t use `abs=0.01` because the app shows cents. Euro totals use `abs=1` because the app shows whole euros.

**What the tests cannot establish:** that the cost-of-carry model matches real ICE quotes (no market data is used), anything about margin or daily settlement cash flows, whether a linear abatement cost curve fits a real company, or how the page looks. The page test reads six headline cards only: a wiring mistake in the two tables, the hedge-tab sentence, the "Effective coverage" and "EUAs still to buy" cards or the custom-quote path would not fail a test (2026-12-06 critic review: 11 of 20 such planted bugs in `app.py` passed; details in `AI_LOG.md`). Those numbers were checked by separate arithmetic on that date instead.

The agent skill in `.agents/skills/check-the-numbers/` tells coding agents how to add checks like these.

## How to run
In a GitHub Codespace, or in VS Code on your laptop (first follow `docs/local-setup.md`; this also works where Codespaces are blocked):
```
pip install -r requirements.txt
pytest
streamlit run app.py
```
The app opens at `localhost:8501`. `.streamlit/config.toml` sets the dark theme the page is designed for. Tested on Python 3.12 (GitHub Actions) and 3.13.

New to Streamlit? `docs/streamlit.md` explains how an app works (the script reruns from top to bottom on every click), with caching, layout and deployment.

## Limitations
- **Not an exchange-connected app:** no real-time or historical market quotes, transaction costs, liquidity, bid–ask quotes, official compliance calculations, risk premium estimation, or investment advice.
- **Simplified futures cash flows:** actual ICE EUA futures are physically delivered; this simulation presents equivalent expiry economics and omits daily variation-margin flows, initial margin, funding and delivery logistics. With 1,000-EUA lots, a small company may not be able to hedge its full exposure without overshooting.
- **Basis and timing risk:** assumes the future price at hedge closeout converges to the EUA compliance purchase price on the same date; real mismatch in time or index can impair the hedge.
- **Physical abatement costs:** assumes continuous marginal costs, no fixed costs, instantaneous and feasible technology. No allowance allocations, banking schedule, timing differences, uncertain actual emissions, or changing policy regime are included.
- **Cut vs. buy uses a spot scenario, not the futures price:** the cut-vs-buy tab compares marginal abatement cost with the user's *base future spot scenario* (default €90/t). A company that hedges could instead compare with the futures price it can lock in today (default €77.28/t), which gives a smaller cut: 17,611 t rather than 21,895 t with the default inputs. Costs are also not discounted between the date cuts are paid for and the date allowances are bought.
- **Model is not a forecast:** the cost-of-carry calculation, optional carry benefit, scenarios and emissions are assumptions, not observed market conditions. Every input is a scenario; nothing on screen is an observed price.

## AI use
AI tools were used throughout, and the team is responsible for all of the output. GitHub Copilot, Claude and ChatGPT were used to build `eua.py` and `app.py`. Claude (Opus 5.5) helped write the hand-check tests. Claude (Fable 5.2, in Chrome) reviewed the repository on 2026-11-30, restored the missing test and theme files, added tests and drafted the update to this page. Claude (Fable 5.2, in Chrome) also made small display fixes on 2026-12-02, and on 2026-12-06 checked the repository against the rubric, ran a critic review of commit `8fd219f`, added the backup screenshots and wrote the matching log rows; it changed no code or tests that day. What we asked, what we kept and how we checked each piece are in `AI_LOG.md`.

## Team contributions
| Name | GitHub username | Main contributions | Own-account commits |
|---|---|---|---|
| Sadie Barbera | `sbarbera34` | Added `eua.py` and `app.py` to the repository, wrote the hand-check tests, started the AI log | [5c977f0](https://github.com/ethanskhan04/Carbon-Future---Derivatives-App-Presentation/commit/5c977f0), [5a90adb](https://github.com/ethanskhan04/Carbon-Future---Derivatives-App-Presentation/commit/5a90adb), [7ceac53](https://github.com/ethanskhan04/Carbon-Future---Derivatives-App-Presentation/commit/7ceac53) |
| Annie Nguyen | `AnnieNguyen0411` | Uploaded the first version of the app (code, tests and theme) and wrote this page's question, method and limitations | [ded1f73](https://github.com/ethanskhan04/Carbon-Future---Derivatives-App-Presentation/commit/ded1f73), [e290c48](https://github.com/ethanskhan04/Carbon-Future---Derivatives-App-Presentation/commit/e290c48) |
| Ethan Khan | `ethanskhan04` | Created the repository; 2026-11-30 review: restored the full tests and theme, app fixes, new tests, README and AI log updates | [commits by ethanskhan04](https://github.com/ethanskhan04/Carbon-Future---Derivatives-App-Presentation/commits/main/?author=ethanskhan04) |

## Project objective: explain and verify
The team can explain what the app computes, why the method fits the question, and how each displayed number was verified, and every member presents part of the group demo. The team is responsible for the output, whoever or whatever wrote the code. The evidence: tests against independent numbers (`tests/`) and `AI_LOG.md` (AI use, the critic's review, examiner practice), scored against `RUBRIC.md`. Every member also makes at least one commit under their own GitHub account (criterion 7).

## Files in this repository
| File | Who uses it | What it is for |
|---|---|---|
| `README.md` | You | This page: the question, data, method, checks, limitations and team |
| `AI_LOG.md` | You | How you used AI, the critic's findings and your fixes, and examiner practice |
| `RUBRIC.md` | You read it | How the app is graded |
| `AGENTS.md` | The agent | Standing rules it reads every session. Add a rule when it repeats a mistake |
| `PLAN.md` | The agent | Notes on the current task, so a new session can pick up where the last one stopped |
| `app.py`, `eua.py`, `tests/`, `data/` | Code | The page, the carbon formulas, the checks, and the (empty) data folder |
| `pricing.py` | Code | The template's Black–Scholes example, kept with its tests; the app does not use it |
| `.streamlit/config.toml` | Streamlit | The dark theme the page is designed for |
| `docs/` | You, when needed | Guides: laptop setup, coding agents, Streamlit, git as a team. `docs/screenshots/` holds the backup screenshots of the app |
| `EU_Carbon_Desk_Streamlit_Updated.zip` | Archive | The first upload of the app, kept for reference; its files now live in the repository itself |

To read a `.md` file with its formatting: on github.com, click it. In a Codespace, right-click it and choose **Open Preview** (Ctrl+Shift+V).

## Working with agents
Set up the agent you want with `docs/agent-setup.md`: GitHub Copilot (free for students), Antigravity CLI, Codex or Claude Code. All of them read `AGENTS.md`. Use each tool's built-in plan mode to plan a step. Two review helpers live in `.github/agents/`:
- `critic`: adversarial review in a new session; cannot edit files; findings go in `AI_LOG.md`
- `examiner`: asks practice questions for the group demo and scores them against `RUBRIC.md`

In Copilot, pick them from the agent menu. In other tools, start a new session and ask the agent to read the file and follow it (`docs/agent-setup.md` has the prompt).

## Working as a team
See `docs/git-and-teamwork.md`: pull before you start, one owner per file, push when a piece of work is done, and what to do when git reports a merge conflict.
