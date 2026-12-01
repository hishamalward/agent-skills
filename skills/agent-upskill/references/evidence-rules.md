# Evidence rules

A finding goes into the report only if all of these are true.

1. **Two independent incidents.** The pattern is in two or more sessions, or two or more commits or
   pull requests. A gap that is open now (a check that nothing runs, a setting that is off) is a
   finding when it caused, or will cause, work again and again. A session and its continuation after a compaction are one session. One exception:
   a single incident with a high cost (data loss, a bad release) can be reported, with a label that
   says it is a single incident.
2. **Evidence that fits the source.** A prompt finding has two or more short quotes with their
   dates. Quote exactly. Do not make the user's words stronger than they are. A finding from the
   agent's actions or from Git has no quote: its evidence is the command counts, the commits or
   the output of a check. **A complaint from the user is not necessary.** Patterns that nobody
   complained about are often the most valuable, because nobody was going to fix them.
3. **Measured numbers.** A count comes from a search or a query that you ran. Say when a count is
   from keyword matches and thus approximate. Never estimate a number and show it as measured.
4. **Verified or not verified.** Label each claim. A claim from a tool report or from a different
   person is "not verified" until you check it against the code, the history or the service.
5. **Not already solved.** Check the instruction file, the installed skills, the scripts and the
   current code. If the toil is already fixed, list it under "already fixed", with no proposal.
6. **A cause, not only a count.** Say why the pattern repeats: no tool exists, a rule exists and did
   not hold, the first answer was too shallow, the fact is not written anywhere.
7. **For a rule that did not hold, measure why.** Before you propose a fix, check in the sessions
   where it failed: was the text of the rule in the session (was its skill loaded, is its file one
   that the agent reads), did the failure come late in a long session (count the compactions),
   and could the agent see the problem at all (a writer cannot see which of its own words the
   reader does not know). Report these numbers. More instruction text is not a fix for text that
   did not hold. Propose a mechanism: a gate, a script, a hook, or a test by a reader that does
   not have the context. If the mechanism belongs to a skill that exists, propose it as a change
   to that skill, not as a new skill.

Do not count as user prompts: text from a context summary, command output, pasted documents, tool
results, and text that a skill or a hook put into the conversation.

Limits to state in each report: the dates the session store covers (stores are often cleaned after
about 30 days), which projects were read, and what was not checked.

Privacy: the report stays on the user's machine. Do not copy secrets, email addresses, customer
data or long passages into it. Refer to other people by role.

## Choosing the type

Choose the type that fully removes the repeat. Do not make a script where judgment is necessary,
and do not make a skill where a file or a service can give the answer.

| Type | Use it when |
|---|---|
| `no-action` | The cost of the repeat is lower than the cost of a fix, or it is already fixed. |
| `habit` | A change in how the user or the agent works is sufficient, with nothing to build. |
| `rule` | One stable fact or instruction is missing from the instruction file. |
| `script` | Files or a service can give the answer with no judgment. |
| `gate` | A rule exists and did not hold, and a place exists that can block the error (CI, a Git hook, the host's merge settings). If no such place exists, use a `script` that does the step correctly and say why a gate was not possible. |
| `skill` | A procedure with several steps that needs judgment and repeats across sessions. |

A skill is the correct type when the work has steps, needs judgment and comes back in many
sessions. Do not choose a smaller type only to avoid a skill. When a skill for the subject exists
and did not prevent the pattern, propose a change to that skill.
