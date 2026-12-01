# agent-skills

Skills for coding agents. Each skill is a folder with a `SKILL.md` file and works in any agent that
reads that format. No skill here depends on one provider.

## Skills

| Skill | What it does |
|---|---|
| [agent-upskill](skills/agent-upskill/SKILL.md) | A monthly improvement cycle. It reads the agent's own session history and the Git history, proposes improvements (a skill, a script, a gate, a rule or a habit), and builds one only after you approve it. |
| [review-page](skills/review-page/SKILL.md) | One compact, visual HTML page for a plan, a review or findings. It has a page kit (before and after, flow, diagram, chart, options, decisions), a check script and a blind read by a reader with no context. |
| [debugging](skills/debugging/SKILL.md) | Investigate before you answer: evidence first, each claim labelled verified or not verified, the root cause, the scope, and fixes with their effects. It has a script that finds guesses with no label. |

## Install

This repository is the source of truth. Install from it, and change skills here first.

```bash
npx skills add hishamalward/agent-skills --global                         # all skills
npx skills add hishamalward/agent-skills --global --skill agent-upskill   # one skill
npx skills update --global        # later, to get changes
```

Or copy `skills/<name>/` into the skills folder of your agent.

## Use agent-upskill

Ask your agent: `agent-upskill`. It writes a report and a small ledger to `~/.local/share/agent-upskill/`,
outside every repository, and asks which proposals you approve. The report uses the page design in
`skills/agent-upskill/assets/report.html`. Then `agent-upskill build <id>` builds
one approved proposal. The next monthly run starts with a check of what was built.

Each agent reads only its own history. Run it one time in each agent that you use.

## Rules for a skill in this repository

1. `name` and `description` only at the top of `SKILL.md`.
2. No tool names of one agent and no provider names in the text.
3. Paths relative to the skill folder.
4. Exact work goes into a script, with a test that one command runs.

`skills/agent-upskill/references/build-skill.md` has the full list.

## Test

```bash
python3 tests/test_agent_upskill.py && python3 tests/test_review_page.py && python3 tests/test_debugging.py
```
