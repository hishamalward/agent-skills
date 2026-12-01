# Build a script, a gate, a rule or a habit

Use this for an approved proposal of one of these types. In each case, follow the project's own
rules for branches, tests and reviews.

## Script

- Look for a script or a command that already does most of it. Extend that first.
- Put it where the project keeps its scripts. Use the language that the nearby scripts use.
- It prints the answer and the reason in plain text. It changes nothing unless its name and its
  help text say so.
- Add one small test, or a self-check that runs with one command.
- Add one line to the instruction file that says when to run it, if agents must know about it.

## Gate

A gate blocks a known error. Use it when a rule exists and did not hold.

- Pick the place nearest to the error: a CI check for what must never merge, a hook for what an
  agent must never run, a pre-commit check for what must never be committed.
- Show that it fails on the old error before you show that it passes on good work. A gate that
  cannot fail is not a gate.
- It must explain itself: the message says what was blocked and what to do.
- A hook that belongs to one agent is not portable. Prefer CI or a Git hook. If only an agent hook
  works, say that it covers one agent only.

### A check that fails on old errors

A check that was never in CI usually fails on the first run, on errors that are months old. Do not
weaken the check and do not wait until all are corrected. Turn it on in three steps:

1. **Record the old errors as a baseline.** Use the tool's own way if it has one (ESLint:
   `eslint --suppress-all` writes `eslint-suppressions.json`; other tools have a baseline file or
   a count limit). CI then fails on each new error and ignores the recorded ones.
2. **Prove the gate.** Add one new error, see the check fail, remove it.
3. **Correct the old errors in a separate change**, then delete the baseline (ESLint:
   `eslint --prune-suppressions`). The baseline is a debt list, so name its size in the report.

Step 1 is in the same change as the gate. Step 3 has no behavior change, except where a rule asks
for one; name each such case for the user.

## Rule

- One rule, one or two lines, in the project's instruction file, in the section where it belongs.
- Name the rule that it replaces, or say in one line why no existing rule covers it.
- If the project keeps reasons in a different page, put the reason there.
- A rule that repeats a rule that did not hold will not hold either. Propose a gate.

## Habit

Nothing to build. Write the habit in one sentence, say who does it (the user or the agent), and
keep the `keep_if` measure. If the habit is for the agent, it needs a rule or it will not survive
the session; build it as a rule.

## For all four

Set the ledger status to `built`, with the path or the pull request. The `keep_if` measure stays
the same; next month's check decides if the item is kept.
