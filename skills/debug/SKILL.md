---
name: debug
description: Investigate before you answer. Use for any bug, error, failed job, wrong number, production incident, support message or error-tracker review, and when the user asks why something happened, asks you to investigate, check, verify or find the root cause. The first answer comes from evidence (production data, logs, a reproduction), not from a guess.
---

# Debugging and investigation

The first answer must be the result of an investigation. A guess that the user must send back
costs more than the time that the investigation takes. `<skill>` below means the folder that
holds this file.

## Before you answer

1. **Write the question as a fact to find.** "Is user 172 on the old release or the new one?", not
   "look at the error".
2. **Read the sources that can prove it, nearest to the event first:** the production data, the
   logs of the service, the error tracker, the product analytics, the code at the revision that is
   deployed, the history of the code, a local reproduction. Use the read access that the project
   gives; its instruction file names the commands. If it names none, look in the project's
   scripts and its docs for the way to read each source, then ask the user. Do not stop at the first source that fits your
   idea.
3. **If a source needs a permission that you do not have, ask one time, at the start.** Name the
   source and what it will prove. Continue with the other sources while you wait. Do not give
   guesses in place of the source. If there is nobody to ask, say in the report which source you
   could not read.
4. **See the failure.** Reproduce it, or find the exact event in the data. If you cannot, say so.
5. **Find the root.** Write the cause line: "X causes Y because Z". Then ask "why is that
   possible?" until you are at the place where the bad state starts. A fix at the place where the
   symptom shows is a symptom fix: say that, and give the fix at the root also.
6. **Find the scope.** How many users, rows or requests have it, since when, and which release or
   change started it. One example is not the scope.
7. **Measure the numbers.** Run the query or the test. A number that you did not measure is an
   estimate: label it, and say how to measure it.

A step that does not fit the question (for example, nothing can be reproduced in a read of a
log) is left out. Say which steps you left out, in the "not checked" part of the report.

## Claims

- Each claim has one label. **Verified**, with its source: the query, the log line, the commit,
  the test. Or **not verified**, with the test that will prove it. An **estimate** and an
  **assumption** are labels also: use them for a number that you did not measure and for a
  thing that you took as given.
- "Might", "probably", "likely" and "should" show that a claim is not verified. Test it, or label
  it. Do not give it as a finding.
- If the main cause is not verified, the investigation is not finished. Say what stops you.
- Do not make silent assumptions. Write each one down, and check those that change the answer.

## Fixes

1. No fix before the cause is known.
2. A bug across components gets a measurement at each boundary before anyone guesses.
3. One hypothesis, one change. Verify, then take the next.
4. Record a failing check before the fix: a test that fails for the stated cause. Run the new
   check against the old code and see it fail. A suite can pass because of the bug.
5. Three failed fixes mean that the design is in question. Do not try a fourth.

For each fix that you propose, say:

- what changes for the user;
- the effect on cost, speed and delay, measured where you can;
- what it needs: a migration, a deploy, a new build of an app, a repair of old data;
- the risk, and how to undo it.

Each gap or defect that you report gets a fix, or one line that says why it gets none. Before you
recommend a fix for production, get one independent review: give the reviewer the evidence, not
your conclusion, and say in the report what the reviewer changed.

## The report

Order: the answer; the cause line; the evidence; the scope; the fixes with their effects; the
decisions for the user; what you did not check. Follow the user's rules for how a report looks;
if there are none, a plain text file is sufficient. The check script reads the words only: it
finds guesses with no label, and it cannot tell if a "verified" claim is true.
Then check it, and correct what it lists:

```bash
python3 <skill>/scripts/check_claims.py <report file>
```
