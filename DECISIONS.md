# Decisions

Start time: 29 Dec 2026, 09:00 IST 
End time: 29 Dec 2026, 21:36 IST

## What the data shows

- Large gets 22/24, so the bar is 20.9, meaning **at least 21 correct**.
- Small is right on all 7 classify requests, in both languages.
- Small is wrong on all 5 Hindi requests that are not classify. On 4 of them its confidence is 0.88 to 0.93.
- Small gets 1 of 3 English reasoning requests right.
- On English extract/summarise, small is right on all 7 up to 2,500 tokens and wrong on both from 3,100.

## Key decisions

**1. Rules on task and language, not confidence alone.** Trying small everywhere with a 0.75 confidence
cut-off gets 19/24 and fails the bar, because small is confidently wrong in Hindi.

**2. Keep some margin instead of taking the cheapest passing rule.** This is the main trade-off:

| Rule | Correct | Saving | Why not |
|---|---|---|---|
| No length limit or confidence check | 21/24 | 66.1% | Exactly on the bar. It knowingly fails long requests, and one more miss breaks it |
| English reasoning to small | 22/24 | 53.8% | Small got only 1 of 3 right |
| **Chosen router** | **23/24** | **44.8%** | |
| Long requests try small first | 23/24 | 43.3% | Costs more here: both long requests fell back |

If the business only cares about the bar on these 24 rows, the 66.1% rule wins. I chose the router
because on a 10-request test where large gets 10/10, a single miss gives 90% and fails the bar.

**3. A confidence check after small.** It never fires on the 24 rows, so its benefit is unproven here.
I kept it because it costs nothing unless it fires, and it may catch a bad answer the other rules miss.

**4. Thresholds sit in the gaps in the data.** 2,800 is the midpoint of 2,500 (right) and 3,100 (wrong).
0.75 sits between 0.62 (wrong) and 0.80 (right) in the segments sent to small. Any token limit from
2,500 to 3,099, or confidence cut-off from 0.63 to 0.80, gives identical results on this data.

**5. Unknown tasks and languages go to large.** An unnecessary large call costs a little money. An
untested small call can cost quality.

## What I cut

- **A trained classifier.** 24 rows are too few, and rules are easier to explain and change.
- **A held-out split.** Some segments have 1 to 3 rows, so a split would mostly measure luck. The 10
  interview requests are the first real test.
- **Real model calls, retries and logging.** There is no model to call in this task.

## Weak spots

- Classify is untested above 2,200 tokens, but the 2,800 limit applies to it as well.
- Hindi summarise and Hindi reasoning are each judged on a single row.
