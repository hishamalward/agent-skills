# Build a skill

Use this only for an approved proposal of type `skill`.

## Before you write

- Find the user's skills repository and its layout. Follow the layout that is there
  (`skills/<name>/SKILL.md`). If you cannot find it, ask the user where the skill goes.
- If an existing skill covers most of the procedure, change that skill instead of a new one.
- Take the procedure from the sessions where it went well, and the corrections from the sessions
  where it did not. The dated quotes in the report show which are which.

## Portability rules

A skill must work in any agent that can read a `SKILL.md` file.

1. The top of the file has `name` and `description` only. No other fields.
2. The description says what the skill does and when to use it, in words that the user types.
3. No tool names of one agent in the text. Write the action ("ask the user", "search the files",
   "start a second agent if you can; if not, do it yourself"), not the tool.
4. No provider or model names, unless the skill is about that provider.
5. Paths are relative to the skill folder. Machine paths come from the user or from a command.
6. Work that must be exact (parsing, counting, a fixed sequence of commands) goes into a script in
   `scripts/`, with the standard library only where possible. The text says when to run it.
7. Keep `SKILL.md` under about 150 lines. Put detail in `references/` and say when to read each
   file.
8. Say what the skill must never do without the user's approval (delete, merge, send, spend).

## Test before you call it built

1. Write `tests/prompts.md` in the skill folder: three to five real requests from the report, each
   with the result that a good run gives and the error that the skill must prevent. Remove private
   data from the requests.
2. Run each request with the skill. If you can start a second agent with no memory of this
   conversation, use it, so that the skill is tested alone. If you cannot, follow the skill
   yourself, step by step, and say that the test was not independent.
3. Compare each run with the expected result. Fix the skill, not the test. Run again.
4. If the skill has a script, the script has a small test that runs with one command.
5. Report: which requests passed, which failed, and what was not tested. A different agent can run
   the same `tests/prompts.md` later; say that in the report.

The user installs or publishes the skill. Do not push, publish or install it yourself unless the
user asks.
