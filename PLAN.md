# PLAN.md

The team's working plan. Agents read and update this file, so a new session can pick up where
the last one stopped. Keep it short; replace old content instead of adding to it.

## Current goal
Have the repository ready for the December 8 group presentation and demo: full tests in the repo, a deployed app, and a complete README and AI log.

## Decisions so far
- 2026-10-27: every price, rate and emissions figure is a hypothetical input typed by the user; no market data files are stored in `data/`.
- 2026-10-27: units are EUR per tonne of CO2e, time in years, rates as continuously compounded annual decimals; one futures lot is 1,000 EUAs (ICE specification).
- 2026-11-30: the tests and theme file that were only inside the uploaded zip now live in `tests/` and `.streamlit/`.
- 2026-11-30: the cut-vs-buy tab keeps using the base spot scenario as the allowance price; the README Limitations section explains the futures-price alternative.
- 2026-12-06: the repository and the live app are both public, so Dr. Velthuis can open them without the collaborator invitation; the invitation only matters if the repository is made private.
- 2026-12-06: backup screenshots of the live app are in `docs/screenshots/`. The critic reviewed commit `8fd219f`; its findings are in AI_LOG.md section 2 and none has been acted on yet.

## Next steps
1. Go through the seven open findings of the 2026-12-06 critic review (AI_LOG.md section 2), check each one, and fill in "What we did". The medium one is about tests that do not read the page's tables.
2. Add the AI_LOG.md row for building `eua.py` and `app.py` (who, when, which tool and model, what was asked, how it was checked).
3. Run the `examiner` agent with all three members and paste its report into AI_LOG.md section 3. Our copy of the examiner returns text to paste and does not write the file. Whoever runs it commits the log from their own account.
4. Open the live app shortly before submitting on Brightspace and again before the demo. Streamlit Community Cloud puts it to sleep after 12 hours without a visit, and waking it takes about a minute.
5. Rehearse the demo once with a timer: 5 to 7 minutes, the purpose in one or two sentences, then two or three features live.

## Open questions
- In what order do the three of us present?
- Which Hull section numbers should the README Method section cite (it names Ch. 3 and Ch. 5)?
- Should the cut-vs-buy tab also show the cut at the futures entry price?
