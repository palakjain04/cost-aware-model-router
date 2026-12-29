"""Cost-aware model router.

    python router.py new_requests.csv    # prints one decision per request
"""
import csv
import sys
from typing import NamedTuple

MAX_SMALL_TOKENS = 2800  # small was right up to 2500 tokens, wrong from 3100 (English extract/summarise)
MIN_SMALL_CONF = 0.75    # in the segments we send to small: right at >= 0.80, wrong at <= 0.62

# (task, language) pairs where the small model has earned trust. Anything else goes to large.
SMALL_SEGMENTS = {
    ("classify", "en"),
    ("classify", "hi"),
    ("extract", "en"),
    ("summarise", "en"),
}


class Decision(NamedTuple):
    model: str         # whose answer we use: "small" or "large"
    small_tried: bool  # True if the small model was called (and must be paid for)
    reason: str


def route(request):
    """Decide from task, lang, tokens and small_conf. Never reads small_ok or large_ok."""
    segment = (request["task"].strip().lower(), request["lang"].strip().lower())

    # Step 1: before any call. Confidence is not used here.
    if segment not in SMALL_SEGMENTS:
        return Decision("large", False, f"{segment[0]}/{segment[1]} not trusted on small")
    if int(request["tokens"]) > MAX_SMALL_TOKENS:
        return Decision("large", False, f"over {MAX_SMALL_TOKENS} tokens")

    # Step 2: the small model has now run, so its confidence is known.
    conf = request.get("small_conf")
    if conf in (None, ""):
        return Decision("small", True, "trusted segment, no confidence given")
    if float(conf) < MIN_SMALL_CONF:
        return Decision("large", True, f"small tried, confidence {conf} too low")
    return Decision("small", True, "trusted segment, confident")


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python router.py requests.csv")
    for row in load(sys.argv[1]):
        d = route(row)
        print(f"{row.get('id', '?'):>4}  {d.model:<5}  {d.reason}")
