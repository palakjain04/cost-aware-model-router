"""Compare the router with the baselines and the alternatives we rejected.

    python evaluate.py [labelled.csv]    # default: data.csv
"""
import sys

from router import MAX_SMALL_TOKENS, MIN_SMALL_CONF, Decision, load, route

PRICE = {"small": 0.20, "large": 3.00}  # USD per 1M input tokens
LATENCY = {"small": 0.4, "large": 2.0}  # seconds
QUALITY_BAR = 0.95                      # share of always-large accuracy

SMALL = Decision("small", True, "")
LARGE = Decision("large", False, "")
CASCADED = Decision("large", True, "")  # paid for small, then large


def confidence_only(r):
    """Try small on everything, fall back on low confidence."""
    conf = r.get("small_conf")
    if conf in (None, ""):
        return SMALL  # same as the router: no confidence means no fallback
    return SMALL if float(conf) >= MIN_SMALL_CONF else CASCADED


def no_length_limit(r):
    """Our segments only: no token limit and no confidence check."""
    return SMALL if r["task"] == "classify" or (r["lang"] == "en" and r["task"] != "reason") else LARGE


def cascade_long(r):
    """Our segments, but long requests try small first instead of going straight to large."""
    return confidence_only(r) if no_length_limit(r) is SMALL else LARGE


def english_reason_small(r):
    """Our rules, but English reasoning goes to small."""
    if r["task"] == "reason" and r["lang"] == "en" and int(r["tokens"]) <= MAX_SMALL_TOKENS:
        return SMALL
    return route(r)


POLICIES = {
    "always small": lambda r: SMALL,
    "always large": lambda r: LARGE,
    "ROUTER": route,
    "alt: confidence only": confidence_only,
    "alt: no length limit": no_length_limit,
    "alt: cascade long ones": cascade_long,
    "alt: en reason to small": english_reason_small,
}


def score(rows, policy):
    correct = cost = seconds = 0
    for r in rows:
        d = policy(r)
        # A fallback calls both models, so it pays for and waits for both.
        called = (["small"] if d.small_tried else []) + (["large"] if d.model == "large" else [])
        correct += int(r[f"{d.model}_ok"])
        cost += sum(PRICE[m] for m in called) * int(r["tokens"]) / 1_000_000
        seconds += sum(LATENCY[m] for m in called)
    return correct, cost, seconds / len(rows)


def main(path):
    rows = load(path)
    large_correct, large_cost, _ = score(rows, lambda r: LARGE)
    print(f"{len(rows)} requests from {path}. Bar: {QUALITY_BAR:.0%} of always-large.\n")
    print(f"{'policy':<24}{'correct':>8}{'accuracy':>10}{'vs large':>10}{'cost USD':>10}{'saving':>8}{'latency':>9}  bar")
    for name, policy in POLICIES.items():
        correct, cost, latency = score(rows, policy)
        # Compare counts, so an all-wrong large model cannot cause a division by zero.
        passed = correct >= QUALITY_BAR * large_correct
        relative = f"{correct / large_correct:.1%}" if large_correct else "n/a"
        print(f"{name:<24}{correct:>5}/{len(rows)}{correct / len(rows):>10.1%}{relative:>10}"
              f"{cost:>10.5f}{1 - cost / large_cost:>8.1%}{latency:>8.2f}s  {'PASS' if passed else 'FAIL'}")

    print("\nRouter mistakes:")
    for r in rows:
        d = route(r)
        if r[f"{d.model}_ok"] == "0":
            print(f"  id {r['id']}: {r['task']}/{r['lang']} {r['tokens']} tokens -> {d.model} ({d.reason})")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data.csv")
