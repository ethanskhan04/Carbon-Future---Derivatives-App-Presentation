# AI log

Three records in one file: how you used AI, what the critic found, and your examiner practice. Add
rows as you go; the rubric (criterion 5) looks for this file.

## 1. AI use
One row per meaningful use, as the syllabus requires. It also shows which parts you need to be able
to explain at the demo.

| Date | Who | Tool and model | What we asked | What we kept or changed | How we checked it |
|---|---|---|---|---|---|
| 2026-10-20 | (name) | GitHub Copilot, Auto | Explain pricing.py and the tests | Nothing changed | Read the code and ran pytest |
| 2026-11-14 | Sadie Barbera (sbarbera34) | Claude (Opus 5.5) | How to add the eua.py and app.py files from Annie's zip to the repo, and help writing hand-check tests for eua.py | Kept the three tests (futures price, 40 lots, rounding down to 26); wrote my own commit message instead of the Copilot suggestion | Worked each number by hand: 75 × e^(0.03 × 1) = 77.28; 80,000 × 50% ÷ 1,000 = 40 lots; 80,000 × 33.3% ÷ 1,000 = 26.64 → 26. Tests passed on GitHub (green ✓) |
| 2026-11-30 | Ethan Khan (ethanskhan04) | Claude (Fable 5.2), Claude in Chrome | Check that the app works and that the README is valid against RUBRIC.md, propose fixes, and build the demo slide deck | Kept: `tests/test_eua.py` and `.streamlit/config.toml` restored unchanged from the zip; `width="stretch"` in place of the deprecated argument; a scenario-order warning; `tests/test_displayed_numbers.py` and `tests/test_app_smoke.py`; README rewritten to the current template; the critic findings below. Not changed: the formulas in `eua.py` | Claude rebuilt the repo at 7ceac53 (file checksums matched GitHub), ran `pytest` (7 passed before, 38 after) and the app (default inputs plus 23 boundary cases, no exceptions), planted 15 bugs in `eua.py` (4 caught before, 15 after), and recomputed the default-screen numbers by separate arithmetic. GitHub Actions ran the tests on each commit |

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
