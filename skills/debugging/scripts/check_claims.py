#!/usr/bin/env python3
"""check_claims.py <report.html|.md|.txt>: find claims in a report that are guesses with no label.

It prints each sentence that has a hedge word ("might", "probably", ...) and no label
("not verified", "estimate", "hypothesis", "assumption"). Exit code 1 if there is a finding.
It reads the words only. It cannot tell if a "verified" claim is true.
"""
import html
import re
import sys

HEDGE = re.compile(r"\b(might|maybe|perhaps|probably|presumably|possibly|likely|unlikely|"
                   r"may (?:be|have|also|not)|could (?:be|have)|should (?:be|have|work|fix)|"
                   r"seems?|appears? to|i (?:think|believe|suspect|guess|assume)|my guess)\b", re.I)
LABEL = re.compile(r"not (?:yet )?(?:verified|proved|proven|measured|checked|confirmed)|unverified|"
                   r"estimate|hypothes[ie]s|assum(?:e|ed|ption)", re.I)


def blocks(raw):
    """Text blocks of the report: one for each paragraph, list item, table row or heading."""
    raw = re.sub(r"(?is)<(style|script)\b.*?</\1>|<!--.*?-->", " ", raw)
    raw = re.sub(r"(?i)</?(p|li|tr|h[1-6]|div|section|article|blockquote|br|pre)\b[^>]*>", "\n", raw)
    return [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", b))).strip() for b in raw.split("\n")]


def check(raw):
    out = []
    text = [b for b in blocks(raw) if b]
    for b in text:
        if b.startswith('"') or b.startswith(">"):  # a quote of a different person is not a claim
            continue
        if LABEL.search(b):  # the label covers its block
            continue
        for s in re.split(r"(?<=[.!?])\s+", b):
            m = HEDGE.search(re.sub(r'"[^"]*"', " ", s))  # quoted words are not the writer's claim
            if m:
                out.append(f'guess with no label ("{m.group(0)}"): {s[:140]}')
    joined = " ".join(text)
    if not re.search(r"\bverified\b", joined, re.I):
        out.append('no claim has the label "verified" or "not verified"')
    if not re.search(r"not (?:checked|verified|measured)|did not (?:check|verify|measure)", joined, re.I):
        out.append("the report does not say what was not checked")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    found = check(open(sys.argv[1], encoding="utf-8", errors="replace").read())
    for line in found:
        print("- " + line)
    print("check_claims: " + (f"{len(found)} finding(s)" if found else "ok"))
    sys.exit(1 if found else 0)
