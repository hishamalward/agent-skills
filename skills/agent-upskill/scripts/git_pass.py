#!/usr/bin/env python3
"""Seven read-only queries on the Git history of the current repository.

Prints a text report. Every number is a lead to inspect, not a finding.
Standard library only. Optional --prs uses the GitHub CLI when it is installed.
"""
import argparse
import collections
import datetime
import glob
import itertools
import json
import os
import re
import statistics
import subprocess

REPAIR = re.compile(r"stale|out of date|outdated|drift|catch(es)? up|no longer|reconcile|realign|forgot|"
                    r"missed|was wrong|never (ran|run|fired|called)|leftover|still (said|says|named)", re.I)
CHECK = re.compile(r"lint|test|typecheck|tsc|check|validate|format", re.I)
DOC = re.compile(r"(^|/)docs?/|\.md$|\.mdx$|\.rst$", re.I)


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True).stdout


def kind(subject):
    m = re.match(r"^([a-z]+)[(:!]", subject)
    return m.group(1) if m else "other"


def load(days):
    out = git("log", f"--since={days} days ago", "--name-only", "--date=iso-strict", "--pretty=@@%h|%ad|%s")
    commits = []
    for block in out.split("@@"):
        lines = block.strip().split("\n")
        if not lines[0]:
            continue
        h, d, s = lines[0].split("|", 2)
        commits.append({"h": h, "d": datetime.datetime.fromisoformat(d), "s": s,
                        "f": [x for x in lines[1:] if x]})
    return sorted(commits, key=lambda c: c["d"])


def late_by(done, merged):
    """Seconds between a merge and the end of a check; a few seconds is noise."""
    f = lambda s: datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
    return (f(done) - f(merged)).total_seconds()


def section(title):
    print(f"\n== {title}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--days", type=int, default=70, help="history window")
    ap.add_argument("--recent", type=int, default=35, help="window for the fix and docs counts")
    ap.add_argument("--prs", action="store_true", help="also check merges before checks ended (needs gh)")
    a = ap.parse_args()

    C = load(a.days)
    if not C:
        print("No commits in the window. Report that, and do not infer anything from it.")
        return
    edge = C[-1]["d"] - datetime.timedelta(days=a.recent)
    R = [c for c in C if c["d"] >= edge]
    print(f"{len(C)} commits in {a.days} days; {len(R)} in the last {a.recent} days")
    by_month = collections.Counter(c["d"].strftime("%Y-%m") for c in C)
    print(f"window starts {C[0]['d'].date()}, so the first and last months are partial")
    print("commits by month:", dict(sorted(by_month.items())),
          "(many more commits for each day in one month often means branches were not squashed then)")

    section(f"1 Commit types, last {a.recent} days")
    print(dict(collections.Counter(kind(c["s"]) for c in R).most_common()))

    section(f"2 Commits that change only documents, last {a.recent} days")
    docs = [c for c in R if c["f"] and all(DOC.search(f) for f in c["f"])]
    print(f"{len(docs)} of {len(R)}")
    lags = []
    for c in docs:
        prev = [p for p in C if p["d"] < c["d"] and p not in docs]
        if prev:
            lags.append((c["d"] - prev[-1]["d"]).total_seconds() / 60)
        print(f"  {c['d'].date()} {c['s'][:110]}")
    if lags:
        print(f"median minutes after the code commit before it: {statistics.median(lags):.0f}")

    section("3 Files changed most often (whole window)")
    churn = collections.Counter(f for c in C for f in c["f"])
    for f, n in churn.most_common(15):
        print(f"  {n:3d} {f}{'' if os.path.exists(f) else '  (file is gone now)'}")

    section("4 Files that change together (commits with 2 to 12 files)")
    pairs = collections.Counter()
    for c in C:
        fs = sorted(set(c["f"]))
        if 2 <= len(fs) <= 12:
            pairs.update(itertools.combinations(fs, 2))
    for (x, y), n in pairs.most_common(12):
        if n >= 4:
            print(f"  {n:3d} {x} <> {y}")

    section("5 Commit subjects that admit a repair, and reverts")
    for c in C:
        if REPAIR.search(c["s"]) or re.search(r"^revert|\brevert\b|roll ?back", c["s"], re.I):
            print(f"  {c['d'].date()} {c['s'][:120]}")

    section(f"6 Fixes, last {a.recent} days")
    fixes = [c for c in R if kind(c["s"]) == "fix"]
    hot = collections.Counter(f for c in fixes for f in c["f"] if not DOC.search(f))
    print("files in 3 or more fix commits (a possible chain of symptom fixes):")
    for f, n in hot.most_common(12):
        if n >= 3:
            print(f"  {n:3d} {f}")
    feats = [c for c in R if kind(c["s"]) == "feat"]
    followed = 0
    for c in feats:
        code = {f for f in c["f"] if not DOC.search(f)}
        after = [d for d in fixes if 0 <= (d["d"] - c["d"]).total_seconds() < 72 * 3600 and code & set(d["f"])]
        followed += bool(after)
        if after:
            print(f"  {len(after)} fix(es) within 72 h after: {c['s'][:90]}")
    print(f"features with a fix on the same files within 72 h: {followed} of {len(feats)} "
          "(shared files, not a proven cause)")

    section("7 Check scripts that the CI files do not mention")
    ci = "".join(open(f, errors="ignore").read() for pat in (".github/workflows/*.y*ml", ".gitlab-ci.yml",
                 ".husky/*", ".pre-commit-config.yaml", "Makefile") for f in glob.glob(pat) if os.path.isfile(f))
    if not ci:
        print("no CI or hook files found")
    for pkg in git("ls-files", "package.json", "*/package.json", "*/*/package.json").split():
        try:
            scripts = json.load(open(pkg)).get("scripts", {})
        except (ValueError, OSError):
            continue
        for name, cmd in scripts.items():
            if CHECK.search(name) and "watch" not in name:
                tool = cmd.split()[0] if cmd.split() else name
                if f"run {name}" not in ci and f"npm {name}" not in ci and tool not in ci:
                    print(f"  {pkg}: \"{name}\" ({cmd[:50]}) is not mentioned")
    print("Confirm each one by a read of the CI files. It is a lead until you do.")

    if a.prs:
        section(f"Extra: pull requests merged more than 60 s before a check ended, last {a.recent} days")
        for c in R:
            m = re.search(r"\(#(\d+)\)\s*$", c["s"])
            if not m:
                continue
            raw = subprocess.run(["gh", "pr", "view", m.group(1), "--json", "mergedAt,statusCheckRollup"],
                                 capture_output=True, text=True).stdout
            try:
                pr = json.loads(raw)
            except ValueError:
                continue
            late = [k for k in pr.get("statusCheckRollup") or []
                    if k.get("completedAt") and pr.get("mergedAt") and late_by(k["completedAt"], pr["mergedAt"]) > 60]
            if late:
                print(f"  #{m.group(1)} merged {pr['mergedAt']}; ended later: "
                      + ", ".join(f"{k.get('name')} {k['completedAt']}" for k in late))


if __name__ == "__main__":
    main()
