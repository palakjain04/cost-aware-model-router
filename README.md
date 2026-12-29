# Cost-aware model router

Sends each request to a small or large model. On the 24 given requests it is **44.8% cheaper** than
always using the large model, with 23/24 correct against 22/24. These are in-sample numbers: the
rules were written after looking at the same 24 rows.

## Run it

Python 3.9+, no dependencies. Run from this folder.

```
python router.py new_requests.csv    # one decision per request, labels not needed
python evaluate.py                   # results table on data.csv
python evaluate.py new_labelled.csv  # same table on another labelled file
python -m unittest                   # tests
```

## How it decides

1. Hindi extract/summarise, all reasoning, and any unknown task or language: **large**.
2. Over 2,800 tokens: **large**.
3. Everything else: **small**. If its confidence is below 0.75, fall back to **large** and pay for both calls.

Steps 1 and 2 happen before any model call. Step 3 uses confidence only after small has been called.

## Results

| Policy | Correct | Accuracy | vs large | Cost (USD) | Saving | Avg latency | Meets 95% bar |
|---|---|---|---|---|---|---|---|
| Always small | 15/24 | 62.5% | 68.2% | 0.00579 | 93.3% | 0.40 s | No |
| Always large | 22/24 | 91.7% | 100% | 0.08685 | 0% | 2.00 s | Yes |
| **Router** | **23/24** | **95.8%** | **104.5%** | **0.04793** | **44.8%** | **1.07 s** | **Yes** |

It beats always-large because small got id 19 right where large failed. That is one row, not evidence
that the router is more accurate. The only miss, id 17, was wrong on both models.

Cheaper rules also pass on this data. [DECISIONS.md](DECISIONS.md) explains why I did not pick them.

## Recommendation

**Ship it gradually, not to all traffic at once.** First run it in shadow mode, then on a small share
of traffic, and expand only if the bar holds on a larger labelled sample.

The reason is sample size. The router sent 14 requests to small and all 14 were right, but with 14
samples the true error rate could still be as high as about 19% (95% upper bound, before allowing for
the rules being chosen on the same rows).

What I would watch in production:

- **Accuracy of small-routed requests**, by task and language: regularly run a random sample through large too, and grade both.
- **Confident mistakes**, especially in Hindi. Confidence does not catch these.
- **Fallback rate.** It is 0% on this data, so any rise means traffic or the small model has changed.
- **Traffic mix**: share sent to large, share over 2,800 tokens, and unknown tasks or languages.
- **Cost per correct answer and p95 latency.** A fallback takes about 2.4 s, slower than large alone.
