# The idea of the ninth real run

This is the text that one drafting task reads. The idea, the person and the person's words are made up for this run by the
AI model that does the self-build. No real person said them, and they are not words of the owner of AIEOS. The software is
not built by the task.

## The idea, in the made-up person's words

"I write down what I spend in a text file, one line each time: the day, what it was for, and how much. At the end of the month
I want to ask the computer how much I spent on each thing and in all. If I made a mistake in a line, tell me which line it is
and do not guess. My file must never be changed."

What the person answered to two first questions:
- "Only I use it, on my own computer. No internet."
- "It is fine if I have to type one short command."

Nothing else was said. The one who drafts decides what is missing and writes each such choice down as an assumption in the
requirement.

## The work

Write three files, and change nothing else. Their names stand in the contract's write set. They are proposals: nothing in them
is approved, and nothing is built. There is no shell in this task: the tool Write makes each file, and the new folder with it.

1. **The requirement** (the file ending `-requirement.md`). It begins with a front matter between two lines `---`, with
   `id` (REQ-001), `version` (v1) and `title`. The body says in plain words who needs what and why, what the program does, what
   it does not do, and the assumptions, each in its own line. The person's words are quoted, never changed.
2. **The specifications** (the file ending `-specifications.md`). One or more, each with its own heading and, right under it, a
   block with `id` (SPEC-001.1, SPEC-001.2 and so on), `version` (v1), `title` and `traces_to` (a list that names REQ-001).
   Under each: its acceptance criteria, each with an id that is used once in the file (AC1, AC2 and so on), each one something
   that a check can decide, with an example of what goes in and what comes out. A wrong line, an empty file and a missing file
   each have a criterion, and so has the promise that the person's file is not changed.
3. **The tasks** (the file ending `-tasks.md`). At least two and at most five task contracts, each in its own block, in the
   order in which they are to be done. Each has all of these fields: `task` (TASK-A, TASK-B and so on: names for this file
   only), `contract_version`, `task_type`, `objective`, `traces_to`, `input_state` (with `base_commit` left as "set when the
   task is made", `depends_on` and `intent_versions`), `write_set`, `read_set`, `forbidden`, `constitution`,
   `acceptance_criteria`, `capabilities`, `risk` (low, medium, high or critical, with one sentence that says why), `autonomy`,
   `verification_plan`, `exit_conditions`, `owner_kept_act`. The verification plan is a list of entries `{gate, check}`; the
   first is `{gate: G0, check: scope}`, and each acceptance criterion of the task is covered by a named test. Every
   acceptance criterion of the specifications is taken up by at least one task, and the file ends with a table that shows which.

The program is written in Python and uses only what comes with it.

## The handoff note

After the three files are written, call the tool `handoff` of the aieos server exactly once, alone in its message. It takes six
lists of short sentences: done (what you wrote), not_done, assumptions, discoveries, risks and proposals. Give an empty list
where there is nothing to say. This call is part of the task: the next session on this work receives the note.
