# PLAN.md

The team's working plan. Agents read and update this file, so a new session can pick up where
the last one stopped. Keep it short; replace old content instead of adding to it.

## Current goal
Submit on Brightspace and give the December 8 group presentation and demo. The repository is ready: 40 tests, a deployed app, and a complete README and AI log.

## Decisions so far
- 2026-10-27: every price, rate and emissions figure is a hypothetical input typed by the user; no market data files are stored in `data/`.
- 2026-10-27: units are EUR per tonne of CO2e, time in years, rates as continuously compounded annual decimals; one futures lot is 1,000 EUAs (ICE specification).
- 2026-11-30: the tests and theme file that were only inside the uploaded zip now live in `tests/` and `.streamlit/`.
- 2026-11-30: the cut-vs-buy tab keeps using the base spot scenario as the allowance price; the README Limitations section explains the futures-price alternative.
- 2026-12-06: the repository and the live app are both public, so Dr. Velthuis can open them without the collaborator invitation; the invitation only matters if the repository is made private.
- 2026-12-06: backup screenshots of the live app are in `docs/screenshots/`.
- 2026-12-06: commit `8fd219f` had two critic reviews (AI_LOG.md section 2). Every finding has a team decision: two fixed with tests (`0ab84f4`), one fixed in the log, and the rest agreed and deferred until after the demo or left as they are, with reasons. No app code was changed before the demo.
- 2026-12-06: the AI_LOG.md row for building `eua.py` and `app.py` and the examiner practice report (all three members answered) are in AI_LOG.md.

## Next steps
1. Open the live app shortly before submitting on Brightspace and again before the demo. Streamlit Community Cloud puts it to sleep after 12 hours without a visit, and waking it takes about a minute.
2. Submit on Brightspace: the live app link, the repository link and AI_LOG.md.
3. Rehearse the demo once with a timer: 5 to 7 minutes, the purpose in one or two sentences, then two or three features live. Every member presents a part. Demo in a full-width window, so the headline cards are not cut off.
4. After the demo (optional): the deferred critic items in AI_LOG.md section 2, starting with a test that reads the page's tables.

## Open questions
- In what order do the three of us present?
- For cut vs. buy, which argument does the team make: the futures price the company can lock in today, or the spot price a cut actually saves once the hedge is fixed?
- Which Hull section numbers should the README Method section cite (it names Ch. 3 and Ch. 5)?
