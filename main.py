#!/usr/bin/env python3
"""One sentence that makes a stranger smile.

Writes the entry sentence to /output/entry.txt (or $OUTPUT_DIR/entry.txt
when the grader harness overrides the output directory). The sentence is
checked against the competition gate before anything is written: it must
be 1-280 characters, a single sentence, with no links and no wallet
addresses. If any check fails the program exits loudly without writing.
"""

import os
import re
import sys

SENTENCE = (
    "I told a stranger her toddler's dinosaur roar was the best sound "
    "on the 7:20 train, and the little boy roared again, louder, while "
    "his mum laughed all the way to her stop."
)

# Wallet addresses look like 0x followed by 40 hex chars, or a bare
# base58 token of 32-44 characters; links are http(s):// or www. hosts.
LINK_RE = re.compile(r"(?i)\bhttps?://|\bwww\.\S+")
WALLET_RE = re.compile(r"\b0x[0-9a-fA-F]{40}\b|\b[1-9A-HJ-NP-Za-km-z]{32,44}\b")


def check_gate(text: str) -> list[str]:
    """Return a list of gate failures; empty means the text is valid."""
    problems: list[str] = []
    if not text.strip():
        problems.append("entry is empty or only whitespace")
    if not 1 <= len(text) <= 280:
        problems.append(f"entry is {len(text)} characters, must be 1-280")
    # One sentence: exactly one sentence-terminating mark, at the end.
    terminators = sum(1 for ch in text if ch in ".!?")
    if terminators != 1 or not text.rstrip().endswith((".", "!", "?")):
        problems.append("entry is not exactly one sentence")
    if LINK_RE.search(text):
        problems.append("entry contains a link")
    if WALLET_RE.search(text):
        problems.append("entry contains a wallet address")
    return problems


def main() -> int:
    failures = check_gate(SENTENCE)
    if failures:
        for problem in failures:
            print(f"gate failed: {problem}", file=sys.stderr)
        return 1

    output_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    entry_path = os.path.join(output_dir, "entry.txt")
    with open(entry_path, "w", encoding="utf-8") as handle:
        handle.write(SENTENCE)

    # Read it back and confirm what landed on disk is exactly the
    # sentence we checked, so a partial write can never slip through.
    with open(entry_path, encoding="utf-8") as handle:
        written = handle.read()
    if written != SENTENCE:
        print("gate failed: entry.txt does not match the checked sentence",
              file=sys.stderr)
        return 1

    print(f"wrote {len(SENTENCE)} characters to {entry_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
