#!/usr/bin/env python3
"""The Funniest One-Line Excuse Your Umbrella Gave for Vanishing in the Rain.

make.fun entry. The brief: ONE funny line, at most 280 characters, the
excuse your umbrella gave for vanishing when it rained, in the umbrella's
own voice, with a sharp twist. English only; no paragraphs, no lists, no
links. Concrete umbrella-specific detail wins: left in a taxi, borrowed
forever, fear of wind, broken ribs, puddle envy.

Gate (from the kit): /output/entry.txt must be UTF-8 text of 1 to 280
characters, not only white space. This program additionally self-checks the
stricter brief constraints (single line, single sentence, first-person
umbrella voice, a vanishing excuse, a concrete umbrella detail, punchline
at the end) before writing anything.

Approach: a small pool of hand-written candidate excuses is scored by
transparent heuristics that mirror the judge's criteria, in the judge's
order: on-topic excuse in the umbrella's voice, sharp twist, umbrella
detail, quotability, and brevity. The best-scoring candidate that passes
every hard check is printed and written out. Deterministic, standard
library only, no network.
"""

from __future__ import annotations

import os
import re
import sys

MAX_CHARS = 280
MIN_CHARS = 1
# Quotable one-liners are short; aim well under the gate.
SOFT_MAX_CHARS = 175

# Hand-written candidate excuses. Each is the umbrella speaking for itself,
# explaining why it was not there when the rain came.
CANDIDATES = [
    # Revision: fear of wind alone was a plain complaint; giving the
    # umbrella a witness-protection programme and a taxi to hide in turns
    # the excuse into a story with the punchline saved for the last words.
    "I did not vanish; after watching the wind flip my cousin inside-out "
    "last Tuesday, I entered witness protection in the back of a taxi.",
    "Sorry, I left with the taxi driver, who at least keeps me in the "
    "front seat instead of a wet hallway corner.",
    "In my defence, you only remember I exist when it rains, and even "
    "then you open me indoors and curse my ribs.",
    "I did not abandon you in the rain; your coworker borrowed me in "
    "March and has been calling it a long-term relationship.",
    "Honestly, the puddles looked so happy without me that I stayed in "
    "the cafe stand and let them have their moment.",
    "I was going to show up, but the forecast said showers and my "
    "therapist said I need boundaries with water.",
]

# The umbrella must be excusing its own vanishing, in first person.
EXCUSE_MARKERS = (
    "i did not vanish", "i left", "in my defence", "in my defense",
    "i did not abandon", "i stayed", "i was going to show up",
    "sorry, i",
)
# Concrete umbrella-specific detail the judge rewards.
UMBRELLA_MARKERS = (
    "wind", "inside-out", "taxi", "ribs", "puddles", "borrowed",
    "open me indoors", "cafe stand", "front seat", "forecast",
    "hallway corner", "rain",
)
# Twist endings: the last clause should reframe the excuse, not explain it.
TWIST_TAILS = (
    "back of a taxi.", "hallway corner.", "curse my ribs.",
    "long-term relationship.", "their moment.", "boundaries with water.",
)
# Flat phrasing that reads like a lost-property form, not a joke.
FLAT_PHRASES = (
    "lost and found", "please return", "i am sorry for the inconvenience",
    "due to circumstances", "unfortunately",
)


def hard_checks(line: str) -> list[str]:
    """Return a list of brief/gate violations; empty means the line passes."""
    problems: list[str] = []
    if not (MIN_CHARS <= len(line) <= MAX_CHARS):
        problems.append(f"length {len(line)} outside {MIN_CHARS}-{MAX_CHARS}")
    if not line.strip():
        problems.append("line is only white space")
    if "\n" in line or "\r" in line:
        problems.append("line contains a newline; it must be one line")
    if line != line.strip():
        problems.append("line has leading/trailing white space")
    enders = re.findall(r"[.!?]", line)
    if len(enders) != 1 or not line.endswith((".", "!", "?")):
        problems.append("line is not exactly one sentence")
    if "http" in line.lower() or "www." in line.lower():
        problems.append("line contains a link")
    if not line.isascii():
        problems.append("line is not plain English ASCII")
    lowered = line.lower()
    if not any(marker in lowered for marker in EXCUSE_MARKERS):
        problems.append("line is not the umbrella excusing its vanishing")
    if " i " not in f" {lowered} " and not lowered.startswith("i "):
        problems.append("line is not in the umbrella's first-person voice")
    if not any(marker in lowered for marker in UMBRELLA_MARKERS):
        problems.append("line has no concrete umbrella-specific detail")
    if any(phrase in lowered for phrase in FLAT_PHRASES):
        problems.append("line uses flat lost-property phrasing")
    # The twist must be the last thing read; an excuse that ends on an
    # explanation instead of a sting loses the first-read laugh.
    if not any(lowered.endswith(tail) for tail in TWIST_TAILS):
        problems.append("line does not end on a recognised twist tail")
    final_clause = re.split(r"[,;:]", line)[-1].strip()
    if len(final_clause.split()) > 11:
        problems.append("final clause is too long to land as a twist")
    # The excuse must name why it vanished (wind, a borrower, a taxi...),
    # not merely apologise for being gone.
    causes = ("wind", "borrowed", "taxi", "puddles", "forecast", "rains")
    if not any(cause in lowered for cause in causes):
        problems.append("line never names a cause for vanishing")
    try:
        line.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("line is not encodable as UTF-8")
    return problems


def score(line: str) -> float:
    """Score a candidate against the judge's criteria, most important first."""
    lowered = line.lower()
    points = 0.0
    # 1. On-topic excuse, umbrella's own voice.
    if any(marker in lowered for marker in EXCUSE_MARKERS):
        points += 40
    # 2. Sharp twist landing at the end.
    if any(lowered.endswith(tail) for tail in TWIST_TAILS):
        points += 18
    # 3./4. Umbrella talking, with concrete umbrella detail.
    points += 5 * sum(1 for marker in UMBRELLA_MARKERS if marker in lowered)
    # 5. Quotable and original: a named relationship or institution beats
    # a plain weather complaint.
    for spark in ("long-term relationship", "therapist", "front seat",
                  "curse my ribs", "their moment", "witness protection",
                  "my cousin"):
        if spark in lowered:
            points += 4
    # Two independent umbrella details in one excuse (a wind injury AND a
    # taxi hideout) read as a real alibi rather than a single gag.
    detail_families = (
        ("wind", "inside-out"), ("taxi",), ("borrowed",), ("puddles",),
        ("ribs",),
    )
    families_hit = sum(
        1 for family in detail_families
        if any(marker in lowered for marker in family)
    )
    if families_hit >= 2:
        points += 8
    # Brevity helps quotability.
    if len(line) <= SOFT_MAX_CHARS:
        points += max(0.0, (SOFT_MAX_CHARS - len(line)) / 10.0)
    else:
        points -= (len(line) - SOFT_MAX_CHARS) / 5.0
    return points


def choose_entry() -> str:
    """Pick the highest-scoring candidate that passes every hard check."""
    eligible = [line for line in CANDIDATES if not hard_checks(line)]
    if not eligible:
        raise SystemExit("no candidate passed the brief self-checks")
    return max(eligible, key=score)


def write_entry(line: str) -> str:
    """Write to /output/entry.txt, falling back to ./entry.txt."""
    for path in ("/output/entry.txt", "./entry.txt"):
        try:
            directory = os.path.dirname(path)
            if directory:
                os.makedirs(directory, exist_ok=True)
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(line + "\n")
            return path
        except OSError:
            continue
    raise SystemExit("could not write entry.txt to /output or the cwd")


def main() -> int:
    entry = choose_entry()
    problems = hard_checks(entry)
    if problems:
        print("self-check failed: " + "; ".join(problems), file=sys.stderr)
        return 1
    print(entry)
    path = write_entry(entry)
    # Round-trip check: the file the gate reads must contain exactly the
    # checked line, so a truncated or re-encoded write can never slip out.
    with open(path, encoding="utf-8") as handle:
        written = handle.read()
    if written != entry + "\n" or hard_checks(written.strip()):
        print("written entry failed round-trip verification", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
