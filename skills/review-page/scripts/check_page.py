#!/usr/bin/env python3
"""check_page.py <page.html>: report what makes a review page hard to read.

It reads one HTML file and prints one line for each finding. Exit code 1 if there is a finding.
It measures; it does not judge the content. Run it before the reader sees the page.
"""
import re
import sys

VISUAL = re.compile(r'<(svg|img|table|pre|canvas|figure)\b|class="[^"]*\b(ba|shot|flow|grid|bars|opts|dec|set|dia|msg|hero)\b', re.I)
LABEL = re.compile(r'\b(phase|revision|rev|round|iteration|pass|milestone)\s?\d+\b', re.I)
HISTORY = re.compile(r'\b(update|correction|edit|addendum)\s*:|\b(as mentioned|as noted|previously|earlier version|in the last round|changed from)\b', re.I)
MAX_PROSE = 150      # words in one section with no visual part
MAX_PARAGRAPH = 70   # words in one paragraph
MAX_PAGE = 2200      # words in the page


def text(html):
    html = re.sub(r'<(style|script)\b.*?</\1>|<!--.*?-->', ' ', html, flags=re.S | re.I)
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html)).strip()


def check(html):
    out = []
    body = re.sub(r'<(style|script)\b.*?</\1>|<!--.*?-->', ' ', html, flags=re.S | re.I)
    if not re.search(r'<title>\s*\S', html, re.I):
        out.append('no <title>')
    if not re.search(r'<h1\b', body, re.I):
        out.append('no <h1>: the page must start with one claim')
    total = len(text(body).split())
    if total > MAX_PAGE:
        out.append(f'{total} words in the page (limit {MAX_PAGE}): cut, or move detail out')
    if not VISUAL.search(body):
        out.append('no visual part in the page (mockup, before and after, chart, flow, diagram, table)')
    parts = re.split(r'(?i)(?=<h2\b)', body)
    for part in parts[1:]:
        title = text(re.search(r'(?is)<h2\b.*?</h2>', part).group(0))[:50]
        words = len(text(part).split())
        if words > MAX_PROSE and not VISUAL.search(part):
            out.append(f'section "{title}": {words} words and no visual part')
    for p in re.findall(r'(?is)<p\b[^>]*>(.*?)</p>', body):
        n = len(text(p).split())
        if n > MAX_PARAGRAPH:
            out.append(f'paragraph of {n} words (limit {MAX_PARAGRAPH}): "{text(p)[:60]}..."')
    plain = text(body)
    labels = sorted({m.group(0) for m in LABEL.finditer(plain)})
    if labels:
        out.append('work labels that a new reader does not know: ' + ', '.join(labels[:8]))
    hist = sorted({m.group(0).lower() for m in HISTORY.finditer(plain)})
    if hist:
        out.append('words of a log, not of the state now: ' + ', '.join(hist[:8]))
    if re.search(r'\b(decision|decide|approve|your call|open question)', plain, re.I) and not re.search(r'class="[^"]*\bdec\b|<ol\b', body):
        out.append('the page speaks about decisions and has no numbered list of them')
    short = sorted({c for c in re.findall(r'<code[^>]*>([^<]{1,80})</code>', body) if re.fullmatch(r'[\w.-]+/', c.strip())})
    if short:
        out.append('folder names with no full path: ' + ', '.join(short[:8]))
    return out


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    found = check(open(sys.argv[1], encoding='utf-8', errors='replace').read())
    for line in found:
        print('- ' + line)
    print('check_page: ' + (f'{len(found)} finding(s)' if found else 'ok'))
    sys.exit(1 if found else 0)
