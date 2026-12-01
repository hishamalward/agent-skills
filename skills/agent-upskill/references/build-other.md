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
