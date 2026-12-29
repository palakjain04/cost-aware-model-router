# AI log

Tool: Claude Code (Claude Opus 5.6). It wrote the first version of the code, tests and documents.

## Main prompts

1. Gave it the assignment PDF and asked: "can we make any solution for this"
2. TODO: add your later prompts

## Where the AI was wrong

**1. A test that did not test what it claimed.** The test for charging both models on a fallback used
a 1,000,000-token request. That is over the 2,800-token limit, so it went straight to large and never
fell back. Noticed because the test run failed: cost was 3.00, not the expected 3.20. Fixed by using
2,000 tokens. The router itself was correct.

**2. TODO:** add a second real example from your own review, and how you noticed it.
