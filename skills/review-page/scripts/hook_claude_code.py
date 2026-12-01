#!/usr/bin/env python3
"""A hook for Claude Code only: check a review page each time the agent writes it.

It reads the hook input on stdin. If the file is an HTML review page, it runs check_page.py (and
check_claims.py of the debug skill for a page with findings) and gives the result back to the
agent as context. It never blocks. Install: see the README of the repository.
"""
import importlib.util
import json
import os
import re
import sys

# Review pages are in these places. HTML in other places is product code or project docs.
PLACES = ("/scratchpad/", "/doc/", "/.local/share/agent-upskill/", "/review-pages/")
HERE = os.path.dirname(os.path.abspath(__file__))


def load(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def findings(path):
    raw = open(path, encoding="utf-8", errors="replace").read()
    out = load(os.path.join(HERE, "check_page.py")).check(raw)
    claims = os.path.join(HERE, "..", "..", "debug", "scripts", "check_claims.py")
    if os.path.exists(claims) and re.search(r"\b(root cause|cause:|investigat|findings?)\b", raw, re.I):
        out += load(claims).check(raw)
    return out


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return
    path = (data.get("tool_input") or {}).get("file_path") or ""
    if not path.endswith(".html") or not any(p in path for p in PLACES) or not os.path.exists(path):
        return
    found = findings(path)
    if not found:
        return
    text = ("review-page check of %s:\n- %s\nCorrect these before the user sees the page, or say why one does not apply. "
            "Then do the blind read." % (os.path.basename(path), "\n- ".join(found[:12])))
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": text}}))


if __name__ == "__main__":
    main()
