# AI log

Three records in one file: how you used AI, what the critic found, and your examiner practice. Add
rows as you go; the rubric (criterion 5) looks for this file.

## 1. AI use
One row per meaningful use, as the syllabus requires. It also shows which parts you need to be able
to explain at the demo.

| Date | Who | Tool and model | What we asked | What we kept or changed | How we checked it |
|---|---|---|---|---|---|
| 2026-11-14 | Sadie Barbera (sbarbera34) | Claude (Opus 5.5) | How to add the eua.py and app.py files from Annie's zip to the repo, and help writing hand-check tests for eua.py | Kept the three tests (futures price, 40 lots, rounding down to 26); wrote my own commit message instead of the Copilot suggestion | Worked each number by hand: 75 × e^(0.03 × 1) = 77.28; 80,000 × 50% ÷ 1,000 = 40 lots; 80,000 × 33.3% ÷ 1,000 = 26.64 → 26. Tests passed on GitHub (green ✓) |
| 2026-11-30 | Ethan Khan (ethanskhan04) | Claude (Fable 5.2), Claude in Chrome | Check that the app works and that the README is valid against RUBRIC.md, propose fixes, and build the demo slide deck | Kept: `tests/test_eua.py` and `.streamlit/config.toml` restored unchanged from the zip; `width="stretch"` in place of the deprecated argument; a scenario-order warning; `tests/test_displayed_numbers.py` and `tests/test_app_smoke.py`; README rewritten to the current template; the critic findings below. Not changed: the formulas in `eua.py` | Claude rebuilt the repo at 7ceac53 (file checksums matched GitHub), ran `pytest` (7 passed before, 38 after) and the app (default inputs plus 23 boundary cases, no exceptions), planted 15 bugs in `eua.py` (4 caught before, 15 after), and recomputed the default-screen numbers by separate arithmetic. GitHub Actions ran the tests on each commit |
| 2026-12-02 | Ethan Khan (ethanskhan04) | Claude (Fable 5.2) | Small fixes after the app was deployed. This row was written on 2026-12-06 from the commit history (`5ccfc63`, `9e96439`, `8fd219f`) | Kept: the hedge tab says "loses €…" when the futures position loses money (it used to say "earns €-…"); thousands separators in the euro columns of both tables; the template's example row removed from this log; PLAN.md brought up to date. Ethan added the live app link to the README himself (`98fe141`) | GitHub Actions ran the 38 tests on each commit and they passed. On 2026-12-06 both app changes were seen in the running app: with the base scenario at €50/t the sentence reads "loses €1,309,636", and both tables show separators |
| 2026-12-06 | Ethan Khan (ethanskhan04) | Claude (Fable 5.2), Claude in Chrome | Check the repository and the live app against RUBRIC.md and the three items to submit on Brightspace, then do the open items it could do | Kept: backup screenshots of the live app in `docs/screenshots/`; the 2026-12-02 row above and this row; the critic review of `8fd219f` in section 2; README lines for the sleep screen, the screenshots, this session and a limit of the tests; PLAN.md brought up to date. Not changed: `app.py`, `eua.py` and the tests. Left for the team: the row for building `eua.py` and `app.py`, the open critic findings, and the examiner practice in section 3 | Claude cloned `8fd219f` and ran `pytest` on a fresh install (38 passed; Python 3.13, Streamlit 1.68), opened the live app and compared its cards with the hand-checked values (all matched), and confirmed that the repository and the app are public and that each member has own-account commits. The critic's checks are in section 2 |

## 2. Critic review
Run the critic agent in a **new chat session**, before each milestone and before the demo. Log every
finding, including the ones you decide not to fix, and say why. Check each finding yourself: a
second agent's opinion is not proof.

**2026-11-30 review of commit `7ceac53`.** Reviewer: Claude (Fable 5.2, Claude in Chrome), in a new session that had written none of the code, working through the checklist in `.github/agents/critic.agent.md` (units, tests, claims, data, edge cases) and running the code. The same session then drafted the fixes listed below, so the fixes themselves have not had a separate critic pass yet.

| Date | Commit reviewed | Finding | Severity (high/med/low) | What we did | Test added |
|---|---|---|---|---|---|
| 2026-11-30 | 7ceac53 | README lists `tests/test_eua.py` and "23 passed", but that file was only inside the uploaded zip; the repo ran 7 tests. Nothing tested the hedge P&L, the abatement cost or the optimal cut. Of 15 bugs planted in `eua.py`, the tests caught 4 | high | Restored `tests/test_eua.py` unchanged from the zip (19 tests) and corrected the README Tests section. The planted-bug check is now 15 of 15 | `tests/test_eua.py` |
| 2026-11-30 | 7ceac53 | For a viewer in light mode the metric cards showed dark text on a dark card, so the headline numbers could not be read: `.streamlit/config.toml` was only inside the zip | high | Restored `.streamlit/config.toml` unchanged from the zip; checked with screenshots in light and dark mode | none (visual check) |
| 2026-11-30 | 7ceac53 | Cut vs. buy compares marginal cost with the base spot scenario (€90/t), not the futures entry price (€77.28/t) the company can lock in. At the futures price the cut is 17,611 t, not 21,895 t | med | No code change: the tab is labeled as a scenario. Documented in README Limitations | `test_cut_at_futures_price_is_smaller_than_at_base_spot` |
| 2026-11-30 | 7ceac53 | The "nearest" rounding test used 48.375 lots, which gives 48 under both floor and nearest, so a truncating bug passed | med | Added cases that tell the modes apart: 0.60 → 1, 48.45 → 48, 48.60 → 49, 0.50 → 1 | `test_nearest_rounding_rounds_to_the_closest_lot` |
| 2026-11-30 | 7ceac53 | No test checked that the allowance bill uses the tonnes left after the cut; billing baseline tonnes passed every test | med | Added a hand-calculated case: (12,000 − 2,000) × 80 = 800,000 | `test_allowance_bill_uses_tonnes_left_after_the_cut` |
| 2026-11-30 | 7ceac53 | The headline numbers on the page were not tied to any independent calculation | med | Added arithmetic checks for each default-screen number and a test that reads them from the rendered page | `tests/test_displayed_numbers.py`, `tests/test_app_smoke.py` |
| 2026-11-30 | 7ceac53 | `app.py` passed `use_container_width`, which Streamlit has deprecated (6 warnings per run), while `requirements.txt` sets no upper version | low | Replaced with `width="stretch"` in three places | `test_app_starts_and_shows_hand_checked_headline_numbers` |
| 2026-11-30 | 7ceac53 | The lower, base and higher scenario prices were not checked for order; with lower above higher the rows kept their names | low | Added an on-screen warning | `test_app_warns_when_scenario_prices_are_out_of_order` |
| 2026-11-30 | 7ceac53 | README still had template placeholders (team, live link, AI use, contributions) and the template's setup instructions | low | README rewritten to the current template. The live link stays open until the app is deployed | none |

Checked on 2026-11-30 with no problem found: units (time in years, rates as continuously compounded decimals, prices in € per tonne); the long-futures sign convention; the 1,000-EUA lot against the ICE specification page; each headline number on the default screen recomputed by separate arithmetic; 23 boundary-input runs of the app without an exception; no API keys or licensed data in the repository.

**2026-12-06 review of commit `8fd219f`.** Reviewer: Claude (Fable 5.2, Claude in Chrome), working through the checklist in `.github/agents/critic.agent.md` and running the code, in a session that had written none of the code or tests. The same session had first checked the repository against the rubric, and after the review it added these log entries and the backup screenshots. It changed no code and no tests, so every finding below is still open: the team checks each one and fills in what it decides.

| Date | Commit reviewed | Finding | Severity (high/med/low) | What we did | Test added |
|---|---|---|---|---|---|
| 2026-12-06 | 8fd219f | The page test reads six headline cards. No test reads the two tables, the hedge-tab sentence, the "Effective coverage" and "EUAs still to buy" cards, or anything on the custom-quote path. Of 20 wiring bugs planted one at a time in a scratch copy of `app.py`, all 38 tests still passed for 11: for example a flipped sign in the scenario table's gain/loss column, all three scenario rows priced at the base price, the carry benefit not divided by 100, and the custom quote ignored. The page is right at this commit: every card and both tables were recomputed by separate methods and matched | med | Open: nothing changed yet. Suggested fix: in `tests/test_app_smoke.py` read `app.dataframe` and compare the three scenario rows with the hand calculations already in `tests/test_displayed_numbers.py` (totals 5,289,636 / 5,929,636 / 6,569,636), add the two cards, one run with a non-zero carry benefit and one with a custom quote. The README Tests section now states this limit | none |
| 2026-12-06 | 8fd219f | `eua.py`: "ceil" rounding at an exact lot count has no test (a bug that turns 48.00 lots into 49 passed every test), and two values returned by `hedge_cash_flows` (`unhedged_tonnes`, `effective_eur_per_tonne`) are neither shown on the page nor tested. Of 14 bugs planted in `eua.py` on this date (a different set from 2026-11-30), the tests failed for 11; these were the other 3 | low | Open. Suggested fix: add `contracts_to_buy(64_000, 0.75, rounding="ceil") == 48`; test the two unused values or delete them | none |
| 2026-12-06 | 8fd219f | Three tests in `tests/test_eua.py` state expected values with no comment naming where they came from: `test_hedge_contracts_never_increase_past_floor_target` (48 / 48 / 49), `test_optimal_abate_zero_when_euas_cheap_and_capacity_when_expensive` and `test_constant_mac_corner_solution` | low | Open. Suggested fix: add the arithmetic as a comment, for example 64,500 × 75% ÷ 1,000 = 48.375 → floor 48, nearest 48, ceil 49 | none |
| 2026-12-06 | 8fd219f | Hedge sizing tab (`app.py` line 195): the formula on screen reads N = round(Q × h ÷ 1,000) whichever rounding mode is selected, and the default is floor (README Method item 2 says floor). With 48.6 target lots the formula suggests 49 and the app buys 48. The caption under the formula is right | low | Open. Suggested fix: name the selected mode in the formula | none |
| 2026-12-06 | 8fd219f | Futures pricing tab (`app.py` line 179): T is shown to two decimals, so 1 month reads "T = 0.08 yr" while the price uses 1/12. Recomputing from the numbers on screen gives €75.18 against the €75.19 displayed at the default 3% rate, and €76.52 against €76.58 at 25%. Maturities that are multiples of 3 months are not affected | low | Open. Suggested fix: show the fraction, for example "T = 1/12 = 0.0833 yr" | none |
| 2026-12-06 | 8fd219f | Cut vs. buy, tie case (`eua.py` line 142): when the cost curve is flat and equal to the base price (for example 60 and 60 with a base price of €60/t), the card shows the full 32,000 t as the cost-minimizing reduction with savings of €0, while the rule on screen says to cut only if the marginal cost is below the price. Every cut costs the same in that case | low | Open. Suggested: leave the code as it is and be ready to explain the tie | none |
| 2026-12-06 | 8fd219f | Display only: the "Reduce (t)" column of the comparison table has no thousands separators (16000, 21895) while every other figure has them; a futures loss prints as €-1,309,636 in the scenario table; the hedge-tab sentence sits in a green box even when it says "loses" | low | Open. Cosmetic | none |

Checked on 2026-12-06 with no problem found: every card on the default screen, the three scenario rows and the three comparison rows, recomputed without `eua.py` (futures price by compounding in a million small steps, futures gain lot by lot, cutting cost by a 200,000-step sum under the cost line, the cheapest cut by a search on total cost); 20 boundary and changed-input runs of the app (0% cut, 0% and 100% hedge, each rounding mode, a base price of 0, rates from −5% to 25%, 1 and 24 months, 1,000 t and 10,000,000 t, flat and steep cost curves, custom quotes of 0.01 and 500, scenarios out of order) with no exception, the cards agreeing with a separate reference in 19 of them (the other is the tie above) and both warnings appearing exactly when they should; units (months ÷ 12, percent ÷ 100, 1,000 EUAs per lot) and the long-futures sign; the README Tests table against `pytest` (38 tests: 3, 9, 19, 3 and 4 per file); the two 2026-12-02 app changes in the running app; the ICE specification page (1,000 EUAs per lot, €0.01 tick, physical delivery) and footnote 5 of the ESMA 2024 report against the README; no API keys or data files in the repository.

## 3. Examiner practice
Before the demo, run the examiner agent with `RUBRIC.md` and paste its report here. Practice scores
do not determine grades.

- Date and commit reviewed:
- Team members (3-5), GitHub usernames, and own-commit links:
- Evidence inspected and evidence it could not see:

| Criterion | Level | Maximum | Awarded | Evidence and next step |
|---|---|---|---|---|
| 1. Finance | | 25 | | |
| 2. Verification | | 25 | | |
| 3. Working app | | 10 | | |
| 4. Data and privacy | | 10 | | |
| 5. Agent supervision | | 10 | | |
| 6. Group presentation and demo (practice) | | 15 | | |

| Student | GitHub username | Own-account commit link | Criterion 7 (5 or 0) |
|---|---|---|---|
| | | | |

Use the level conversion in `RUBRIC.md`. Mark evidence the examiner could not see "not assessed",
and report a complete total only when every criterion is assessed.
