# agent-skills

Skills for coding agents. Each skill is a folder with a `SKILL.md` file and works in any agent that
reads that format. No skill here depends on one provider.

## Skills

| Skill | What it does |
|---|---|
| [upskill](skills/upskill/SKILL.md) | A monthly improvement cycle. It reads the agent's own session history and the Git history, proposes improvements (a skill, a script, a gate, a rule or a habit), and builds one only after you approve it. |

## Install

This repository is the source of truth. Install from it, and change skills here first.

```bash
npx skills add hishamalward/agent-skills --global
npx skills update --global        # later, to get changes
```

Or copy `skills/<name>/` into the skills folder of your agent.

## Use upskill

Ask your agent: `upskill`. It writes a report and a small ledger to `~/.local/share/upskill/`,
outside every repository, and asks which proposals you approve. Then `upskill build <id>` builds
one approved proposal. The next monthly run starts with a check of what was built.

Each agent reads only its own history. Run it one time in each agent that you use.

## Rules for a skill in this repository

1. `name` and `description` only at the top of `SKILL.md`.
2. No tool names of one agent and no provider names in the text.
3. Paths relative to the skill folder.
4. Exact work goes into a script, with a test that one command runs.

`skills/upskill/references/build-skill.md` has the full list.

## Test

```bash
python3 tests/test_upskill.py
```
