# AI log

Tool: Claude Code (Claude Opus 5.6). It wrote the first version of the code, tests and documents.

## Main prompts

1. Gave it the assignment PDF and asked: "can we make any solution for this"
2. "what is the problem and what is the solution explain it to me please"
3. Asked it to prepare a git repo for submission, with me as the only author.
4. Asked it to help complete this log and DECISIONS.md. It checked the code again while doing so.

## Where the AI was wrong

**1. A test that did not test what it claimed.** The test for charging both models on a fallback used
a 1,000,000-token request. That is over the 2,800-token limit, so it went straight to large and never
fell back. Noticed because the test run failed: cost was 3.00, not the expected 3.20. Fixed by using
2,000 tokens. The router itself was correct.

**2. The evaluation crashed when confidence was missing.** The router accepts a request with no
`small_conf`, but the "confidence only" comparison in `evaluate.py` did not, so the whole evaluation
stopped with a `ValueError`. The first tests missed it because they only covered the router. Noticed
in the later check, by blanking the `small_conf` column in `data.csv` and running both scripts: the
router worked and the evaluation crashed. Fixed by treating missing confidence the same way in both
places, and added a test that runs every policy without confidence.
