# Evidence rules

A finding goes into the report only if all of these are true.

1. **Two independent incidents.** The pattern is in two or more sessions, or two or more commits or
   pull requests. A session and its continuation after a compaction are one session. One exception:
   a single incident with a high cost (data loss, a bad release) can be reported, with a label that
   says it is a single incident.
2. **The user's own words.** Each prompt finding has two or more short quotes with their dates.
   Quote exactly. Do not make the user's words stronger than they are.
3. **Measured numbers.** A count comes from a search or a query that you ran. Say when a count is
   from keyword matches and thus approximate. Never estimate a number and show it as measured.
4. **Verified or not verified.** Label each claim. A claim from a tool report or from a different
   person is "not verified" until you check it against the code, the history or the service.
5. **Not already solved.** Check the instruction file, the installed skills, the scripts and the
   current code. If the toil is already fixed, list it under "already fixed", with no proposal.
6. **A cause, not only a count.** Say why the pattern repeats: no tool exists, a rule exists and did
   not hold, the first answer was too shallow, the fact is not written anywhere.

Do not count as user prompts: text from a context summary, command output, pasted documents, tool
results, and text that a skill or a hook put into the conversation.

Limits to state in each report: the dates the session store covers (stores are often cleaned after
about 30 days), which projects were read, and what was not checked.

Privacy: the report stays on the user's machine. Do not copy secrets, email addresses, customer
data or long passages into it. Refer to other people by role.

## Choosing the type

Use the smallest result that removes the repeat. Go down this list and stop at the first that works.

| Type | Use it when |
|---|---|
| `no-action` | The cost of the repeat is lower than the cost of a fix, or it is already fixed. |
| `habit` | A change in how the user or the agent works is sufficient, with nothing to build. |
| `rule` | One stable fact or instruction is missing from the instruction file. |
| `script` | Files or a service can give the answer with no judgment. |
| `gate` | A rule exists and did not hold, and a place exists that can block the error (CI, a Git hook, the host's merge settings). If no such place exists, use a `script` that does the step correctly and say why a gate was not possible. |
| `skill` | A procedure with several steps that needs judgment and repeats across sessions. |

If most proposals in a report are skills, check the list again: a skill is the most expensive type
to build and to keep.
