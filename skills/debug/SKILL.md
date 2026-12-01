---
name: debug
description: Investigate before you answer. Use for a bug, failed job, unexpected result, production incident, error-tracker review or support report that needs investigation, and when the user asks what caused an observed problem. Investigate from evidence and present the findings in a visual HTML report.
---

# Debugging and investigation

The first answer must be the result of an investigation. A guess that the user must send back
costs more than the time that the investigation takes. `<skill>` below means the folder that
holds this file.

## Before you answer

1. **Write the question as a fact to find.** "Is user 172 on the old release or the new one?", not
   "look at the error".
2. **Read the sources that can prove it, nearest to the event first:** the production data, the
   logs of the service, the error tracker, the product analytics, the code at the revision that
   is deployed, the history of the code, a local reproduction. Use the read access that the
   project gives; its instruction file names the commands. If it names none, look in the
   project's scripts and its docs for the way to read each source, then ask the user. Do not
   stop at the first source that fits your idea. When two explanations fit, identify the
   observation that distinguishes them. During planning, run the distinguishing read-only check
   when access permits. If it is blocked, say which conclusion depends on it.
3. **If a source needs a permission that you do not have, ask one time, at the start.** Name the
   source and what it will prove. Continue with the other sources while you wait. Do not give
   guesses in place of the source. If there is nobody to ask, say in the report which source you
   could not read.
4. **See the failure.** Reproduce it, or find the exact event in the data. If you cannot, say so.
5. **Find the root.** Write the cause line: "X causes Y because Z". Then ask "why is that
   possible?" until you are at the place where the bad state starts. A fix at the place where the
   symptom shows is a symptom fix: say that, and give the fix at the root also.
6. **Find the scope.** How many users, rows or requests have it, since when, and which release
   or change started it. One example is not the scope. Match the event time and failing path to
   the build actually running. Where clients ship separately, report applicability, verification
   and rollout for each affected platform.
7. **Measure the numbers.** Run the query or the test. For a performance claim, give the
   workload, environment, baseline and measured result together. Label any projection from that
   result. A number that you did not measure is an estimate: label it, and say how to measure
   it.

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
4. For a reproducible code defect, run a regression check against the old code and see it fail for
   the stated cause. For an operational failure, capture the event or query that demonstrates
   it. Recheck the affected path after the fix.
5. After a failed fix, identify what the result ruled out. If another attempt would teach you
   nothing, stop changing code and revisit the cause.

For each fix that you propose, say:

- what changes for the user;
- the effect on cost, speed and delay, measured where you can;
- what it needs: a migration, a deploy, a new build of an app, a repair of old data;
- the risk, and how to undo it.

Each gap or defect that you report gets a fix, or one line that says why it gets none. Get an
independent review before recommending a production fix with substantial user impact, data risk
or a difficult rollback. Give the reviewer the evidence and record any change to the
recommendation.

## The report

Deliver one HTML investigation report. Use the review-page skill to present the findings when it
is available. When debug is installed alone, write the HTML directly. Follow any explicit format
the user requests.

Open with the answer and a visual of what went wrong. For a failed process, trace the observed
states and mark the first failing transition with its evidence. For a UI issue, show the affected
screen or a labelled sketch. Distinguish observed states from proposed or unverified ones.
Include the cause, scope, fix and its effects, any open decision, and what remains unchecked.

For a written report, use the following wording check when helpful. Verify each causal finding
against the cited observation.

```bash
python3 <skill>/scripts/check_claims.py <report file>
```
