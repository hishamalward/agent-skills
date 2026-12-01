"""Self-check for the agent-upskill scripts. Run: python3 tests/test_upskill.py"""
import json
import os
import subprocess
import sys
import tempfile

SCRIPTS = os.path.join(os.path.dirname(__file__), "..", "skills", "agent-upskill", "scripts")


def run(script, args, cwd, home):
    env = dict(os.environ, HOME=home, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")
    return subprocess.run([sys.executable, os.path.join(SCRIPTS, script), *args], cwd=cwd, env=env,
                          capture_output=True, text=True, check=True).stdout


def user(text, **extra):
    return json.dumps({"type": "user", "timestamp": "2026-01-02T03:04:05Z", "message": {"content": text}, **extra})


with tempfile.TemporaryDirectory() as tmp:
    tmp = os.path.realpath(tmp)
    home, repo, out = (os.path.join(tmp, d) for d in ("home", "my_repo", "out"))
    os.makedirs(repo)

    # prompts.py, Claude store: the folder name replaces each non-alphanumeric character with "-".
    store = os.path.join(home, ".claude", "projects", "".join(c if c.isalnum() else "-" for c in repo))
    os.makedirs(store)
    with open(os.path.join(store, "abcdef12-0000.jsonl"), "w") as f:
        f.write("\n".join([
            user("do post cleanup, mail me at someone@example.com"),
            user("<system-reminder>ignore</system-reminder>"),
            user("hidden", isMeta=True),
            user("This session is being continued from a previous conversation that ran out of context."),
            user([{"type": "tool_result", "content": "x"}]),
            json.dumps({"type": "assistant", "message": {"content": [
                {"type": "tool_use", "name": "Bash", "input": {"command": "S=/tmp/x; cd a && git status"}}]}}),
        ]))
    run("prompts.py", ["--agent", "claude", "--project", repo, "--out", out], repo, home)
    lines = open(os.path.join(out, "prompts.txt")).read().splitlines()
    stats = json.load(open(os.path.join(out, "stats.json")))
    assert len(lines) == 1 and "do post cleanup" in lines[0], lines
    assert "someone@example.com" not in lines[0] and "<redacted>" in lines[0], lines
    assert stats["compactions"] == 1 and stats["commands"] == [["git status", 1]], stats

    # prompts.py, Codex store: only sessions whose cwd is the project.
    cx = os.path.join(home, ".codex", "sessions", "2026", "01", "02")
    os.makedirs(cx)
    for name, cwd in (("rollout-a.jsonl", repo), ("rollout-b.jsonl", "/somewhere/else")):
        with open(os.path.join(cx, name), "w") as f:
            f.write("\n".join(json.dumps(o) for o in [
                {"type": "session_meta", "timestamp": "2026-01-02T03:04:05Z", "payload": {"cwd": cwd}},
                {"type": "response_item", "payload": {"type": "message", "role": "user", "content": [
                    {"type": "input_text", "text": "<environment_context>x</environment_context>"},
                    {"type": "input_text", "text": "status update?"}]}},
                {"type": "response_item", "payload": {"type": "custom_tool_call", "name": "shell"}},
            ]))
    text = run("prompts.py", ["--agent", "codex", "--project", repo, "--out", out], repo, home)
    assert "1 sessions, 1 prompts" in text, text

    # git_pass.py: a docs-only commit, a fix after a feature, a check script that CI does not call.
    def commit(msg, files):
        for path, body in files.items():
            os.makedirs(os.path.dirname(os.path.join(repo, path)) or repo, exist_ok=True)
            open(os.path.join(repo, path), "a").write(body)
        subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", msg],
                       cwd=repo, check=True)

    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    commit("feat: add a", {"a.py": "1\n", "package.json": '{"scripts":{"lint":"eslint","test":"vitest run"}}',
                           ".github/workflows/ci.yml": "run: npm test\n"})
    commit("fix: a again", {"a.py": "2\n"})
    commit("docs: record that a is live", {"docs/state.md": "live\n"})
    text = run("git_pass.py", [], repo, home)
    assert "1 of 3" in text, text                                   # docs-only
    assert "within 72 h: 1 of 1" in text, text                      # fix after the feature
    assert '"lint" (eslint) is not mentioned' in text, text         # check that CI does not call
    assert '"test"' not in text.split("== 7")[1], text              # the test script is called

print("ok")
