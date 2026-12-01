#!/usr/bin/env python3
"""Read one agent's own session store and write a digest of what the user typed.

Output (in --out DIR): prompts.txt (one line per user prompt) and stats.json.
Standard library only. Reads; never writes to a session store.
"""
import argparse
import collections
import glob
import json
import os
import re
import subprocess
import time

NOISE = ("<local-command", "<task-notification", "<bash-", "<environment_context",
         "<user_instructions", "<turn_aborted", "Base directory for this skill")
SECRET = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|\b(?:sk|pk|ghp|gho|xox[abp])[-_][\w-]{12,}|\b[A-Za-z0-9+/_-]{40,}\b")
HEADS = ("git", "gh", "npm", "npx", "python3", "python", "railway", "docker", "kubectl", "make", "cargo", "go")


def clean(text):
    text = re.sub(r"<system-reminder>.*?</system-reminder>", "", text, flags=re.S)
    return re.sub(r"\s+", " ", text).strip()


def command_head(cmd):
    cmd = re.sub(r"^((cd [^&;]+|\w+=(\$\([^)]*\)|\"[^\"]*\"|\S*))\s*(&&|;)?\s*)+", "", cmd.strip())
    words = cmd.split()
    if not words:
        return ""
    return " ".join(words[:2]) if words[0] in HEADS else words[0][:40]


def new_session(sid):
    return {"id": sid, "first": None, "last": None, "prompts": 0, "tool_calls": 0,
            "compactions": 0, "interrupts": 0}


def add_prompt(state, sess, ts, text):
    """Classify one user text. Returns nothing; updates state and session."""
    text = clean(text)
    if not text or text.startswith(NOISE):
        return
    if "This session is being continued from a previous conversation" in text[:120]:
        sess["compactions"] += 1
        return
    if "[Request interrupted" in text[:60]:
        sess["interrupts"] += 1
        return
    if text.startswith(("<command-name>", "<command-message>")):
        name = re.search(r"<command-name>(.*?)</command-name>", text)
        state["slash_commands"][name.group(1) if name else "?"] += 1
        return
    if not re.sub(r"\[Image #\d+\]", "", text).strip():
        state["not_counted"]["image only"] += 1
        return
    tag = ""
    if re.match(r"[\"'\s]*<pasted_content", text):
        # A paste with no words of the user's own is evidence to read, not a prompt to count.
        state["not_counted"]["pasted text only"] += 1
        tag = "[pasted] "
    else:
        sess["prompts"] += 1
    if len(text) > state["width"]:
        state["not_counted"]["cut at --width (still counted)"] += 1
    state["prompts"].append((ts or "", sess["id"], tag + SECRET.sub("<redacted>", text)[:state["width"]]))


def read_claude(path, state):
    sess = new_session(os.path.basename(path)[:8])
    for line in open(path, errors="ignore"):
        try:
            o = json.loads(line)
        except ValueError:
            continue
        ts = o.get("timestamp")
        if ts:
            sess["first"] = sess["first"] or ts
            sess["last"] = ts
        if o.get("isSidechain") or o.get("isMeta"):
            continue
        content = (o.get("message") or {}).get("content")
        if o.get("type") == "user":
            texts = [content] if isinstance(content, str) else [
                b.get("text", "") for b in content or [] if isinstance(b, dict) and b.get("type") == "text"]
            for t in texts:
                add_prompt(state, sess, ts, t)
        elif o.get("type") == "assistant" and isinstance(content, list):
            for b in content:
                if isinstance(b, dict) and b.get("type") == "tool_use":
                    sess["tool_calls"] += 1
                    state["tools"][b.get("name", "?")] += 1
                    inp = b.get("input") or {}
                    if b.get("name") == "Bash":
                        state["commands"][command_head(inp.get("command", ""))] += 1
                    if b.get("name") == "Skill":
                        state["skills"][inp.get("skill", "?")] += 1
    return sess


def read_codex(path, state, projects):
    sess = new_session(os.path.basename(path)[-17:-6])
    owned = projects is None
    for line in open(path, errors="ignore"):
        try:
            o = json.loads(line)
        except ValueError:
            continue
        p = o.get("payload") if isinstance(o.get("payload"), dict) else {}
        ts = o.get("timestamp")
        if ts:
            sess["first"] = sess["first"] or ts
            sess["last"] = ts
        if o.get("type") == "session_meta":
            cwd = p.get("cwd") or ""
            owned = projects is None or any(cwd == r or cwd.startswith(r + os.sep) for r in projects)
            if not owned:
                return None
        elif o.get("type") == "response_item":
            kind = p.get("type", "")
            if kind == "message" and p.get("role") == "user":
                for b in p.get("content") or []:
                    if isinstance(b, dict) and b.get("text"):
                        add_prompt(state, sess, ts, b["text"])
            elif kind.endswith("_call"):
                sess["tool_calls"] += 1
                state["tools"][p.get("name") or kind] += 1
    return sess if owned else None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--agent", required=True, choices=["claude", "codex"],
                    help="the agent that runs this script; it reads only its own store")
    ap.add_argument("--project", action="append",
                    help="project root (repeatable; default: the Git root of the current folder)")
    ap.add_argument("--all-projects", action="store_true")
    ap.add_argument("--list-projects", action="store_true",
                    help="print each project in the store with its session count, then stop")
    ap.add_argument("--days", type=int, default=35)
    ap.add_argument("--width", type=int, default=600, help="characters kept for each prompt")
    ap.add_argument("--out", help="output folder, outside every repository")
    a = ap.parse_args()
    home = os.path.expanduser("~")
    cutoff = time.time() - a.days * 86400
    if a.list_projects:
        seen = collections.Counter()
        if a.agent == "claude":
            for f in glob.glob(os.path.join(home, ".claude", "projects", "*", "*.jsonl")):
                if os.path.getmtime(f) >= cutoff:
                    seen[os.path.basename(os.path.dirname(f))] += 1
        else:
            for f in glob.glob(os.path.join(home, ".codex", "sessions", "**", "*.jsonl"), recursive=True):
                if os.path.getmtime(f) >= cutoff:
                    with open(f, errors="ignore") as fh:
                        first = fh.readline()
                    try:
                        seen[json.loads(first).get("payload", {}).get("cwd") or "?"] += 1
                    except ValueError:
                        seen["?"] += 1
        for name, n in seen.most_common():
            print(f"{n:4d} {name}")
        return
    if not a.out:
        ap.error("--out is required")

    if a.all_projects:
        projects = None
    else:
        roots = a.project or [subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True,
                                             text=True).stdout.strip() or os.getcwd()]
        projects = [os.path.realpath(os.path.expanduser(r)) for r in roots]
    state = {"prompts": [], "tools": collections.Counter(), "commands": collections.Counter(),
             "skills": collections.Counter(), "slash_commands": collections.Counter(),
             "not_counted": collections.Counter(), "width": a.width}
    sessions = []
    if a.agent == "claude":
        base = os.path.join(home, ".claude", "projects")
        dirs = glob.glob(os.path.join(base, "*")) if projects is None else [
            os.path.join(base, re.sub(r"[^A-Za-z0-9]", "-", r)) for r in projects]
        files = [f for d in dirs for f in glob.glob(os.path.join(d, "*.jsonl"))]
        for f in sorted(f for f in files if os.path.getmtime(f) >= cutoff):
            sessions.append(read_claude(f, state))
    else:
        files = glob.glob(os.path.join(home, ".codex", "sessions", "**", "*.jsonl"), recursive=True)
        for f in sorted(f for f in files if os.path.getmtime(f) >= cutoff):
            s = read_codex(f, state, projects)
            if s:
                sessions.append(s)
    sessions = [s for s in sessions if s["prompts"] or s["tool_calls"]]

    os.makedirs(a.out, exist_ok=True)
    state["prompts"].sort()
    with open(os.path.join(a.out, "prompts.txt"), "w") as f:
        for ts, sid, text in state["prompts"]:
            f.write(f"{sid} {ts[:16]}Z | {text}\n")
    stats = {
        "agent": a.agent, "projects": projects or "all", "days": a.days,
        "sessions": len(sessions), "prompts": sum(s["prompts"] for s in sessions),
        "lines_in_prompts_txt": len(state["prompts"]), "notes": dict(state["not_counted"]),
        "timestamps": "UTC",
        "compactions": sum(s["compactions"] for s in sessions),
        "interrupts": sum(s["interrupts"] for s in sessions),
        "first": min((s["first"] for s in sessions if s["first"]), default=None),
        "last": max((s["last"] for s in sessions if s["last"]), default=None),
        "tools": state["tools"].most_common(25), "commands": state["commands"].most_common(40),
        "skills_used": state["skills"].most_common(), "slash_commands": state["slash_commands"].most_common(),
        "session_list": sessions,
    }
    with open(os.path.join(a.out, "stats.json"), "w") as f:
        json.dump(stats, f, indent=1)
    print(f"{a.agent}: {stats['sessions']} sessions, {stats['prompts']} prompts, "
          f"{stats['compactions']} compactions, {stats['first']} to {stats['last']} (UTC)")
    print("notes:", stats["notes"] or "none")
    print(f"wrote {a.out}/prompts.txt and stats.json")
    if not sessions:
        print("No sessions found. Check --agent, --project and --days before you report anything.")


if __name__ == "__main__":
    main()
