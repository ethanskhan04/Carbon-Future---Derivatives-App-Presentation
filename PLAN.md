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

## Next steps
1. Confirm Dr. Velthuis has accepted the collaborator invitation re-sent to `velthuis` on 2026-11-30 (the first one expired; GitHub invitations lapse after 7 days).
2. Deploy on Streamlit Community Cloud (share.streamlit.io) and put the link in the README's "Live app" line.
3. Add the AI_LOG.md row for building `eua.py` and `app.py`, and remove the template's example row if nobody did that step.
4. Run the `critic` agent in a new Copilot session on the latest commit and log its findings in AI_LOG.md section 2.
5. Run the `examiner` agent with all three members and paste its report into AI_LOG.md section 3.
6. Add backup screenshots of the four tabs in `docs/screenshots/`.

## Open questions
- How long is the presentation slot, and in what order do the three of us present?
- Which Hull section numbers should the README Method section cite (it names Ch. 3 and Ch. 5)?
- Should the cut-vs-buy tab also show the cut at the futures entry price?
