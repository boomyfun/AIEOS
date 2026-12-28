# DEF-0265: five sentences that the late reviews found untrue or misleading still stand

- Status: open
- Opened: 2026-12-24 (session a8e50aac; the late reviews of DEF-0262)
- Deferred by: decision agent (A41, A51), D-11424 (5), recorded under D-11425
- Decision group: A (texts in src, tests and native/go; a change of resume_check.py needs a new pin, a historical copy and its own A66 decision)
- Blocks v0.1: no (each is a docstring, a comment or a message text; every branch involved fails closed)
- Scheduled in: v0.2 or later (concept section 16): text only, no point is a contract breach, a wrong check result, a lost record, a secret or an owner matter (master plan section 6 point (6) (g)); a task that changes one of the files may take its point earlier

## What
- (i) src/aieos_bootstrap/decision_replay.py :181-:182: "The record cannot choose the engine" is untrue on the historical path.
- (ii) tests/integration/test_decision_replay_real_record.py :1-:3: line 13 is said to be replayed with the checked tree's engine; it is replayed through the historical copy.
- (iii) src/aieos_bootstrap/resume_check.py :46-:47: no Resume Check fixture named until TASK-005b; stale.
- (iv) tests/unit/test_execution.py :731-:732: the docstring omits deferred_items.
- (v) src/aieos_bootstrap/resume_check.py :334 and native/go/resume/resume.go :500: a limit of more than 4300 digits is reported as "not in the form of specification 2".

What goes wrong if it is not done: a reader is misled.

## Why deferred
Text only; a change of resume_check.py moves its pin.

## Resume when
A task changes one of the files named.

## Depends on
Related: DEF-0262 (done, the source), DEF-0225 (done).

## Search before opening (rule 19 B5c)
Grep over docs/Deferred, pattern `record cannot choose|TASK-005b|not in the form of specification|omits deferred_items|replayed with the checked tree|R10Purity|AC10, AC11`: hits in DEF-0027 (done), 0029 and 0030 (TASK-005b, another condition), 0049 (another test) and 0225 (done). No open item names these conditions.

## Log
- 2026-12-24: opened (D-11424 (5), recorded under D-11425).
- 2026-12-25 (TASK-341, docs/runs/TASK-341-acceptance.md): a sixth point: src/aieos_bootstrap/records.py :76 cites specification 2 ':283' for the keys recorded and not checked; that text now stands at :287. Text only; Blocks v0.1: no.
- 2026-12-25 (session a8e50aac; TASK-345, docs/runs/TASK-345-acceptance.md; decided by: decision agent (A41, A51), D-11539 and D-11541): point (i) is done (TASK-345, AC7). Two more points, and two sentences checked with them. src/aieos_bootstrap/engines/__init__.py :1 to :2 is untrue with a copy of the governor in the folder. src/aieos_bootstrap/decision_replay.py :938 to :939 leaves out that with --governor-pin X --historical-governor X a record of X takes the present path (the code and the module docstring are right). The same file's :161 and :287 say "only the engine is pinned": the governor is pinned too, by --governor-pin, so both are misleading. Text only; Blocks v0.1: no.
- 2026-12-25 (session a8e50aac; TASK-346, docs/runs/TASK-346-acceptance.md; decided by: decision agent (A41, A51), D-11550 and D-11552): point (ii) is done (TASK-346: the docstring of tests/integration/test_decision_replay_real_record.py). One more sentence of the same kind: the comment at src/aieos_bootstrap/startup.py :399 says step 0 runs before any append of this start, while the launcher appends the gone sessions' records before it (second review of TASK-346; D-11549). Text only; Blocks v0.1: no.
- 2026-12-26 (session a8e50aac; TASK-353, docs/runs/TASK-353-acceptance.md; decided by: decision agent (A41, A51), D-11651): the sixth point is done (records.py cites section 6.2 where it cited ':283'). Four more: that sentence cites section 6.2 also for "no value of it gives or takes a class or any standing", which is said in section 10 point 9; the sentence itself is also out of date, at the base already: rule (E) of derived_channel.py (:208 to :232) lowers a record of the external CI class whose ci_run matches no re-fetched step; the docstring of check_held_scope_review reads as if it checked the form of the binding's hash, which the rule 6.2:approval_binding does; three line citations of records.py went stale by 9 lines (src/aieos_bootstrap/reverify.py :30, specification 2 :154, specification 7 :63). Text only; Blocks v0.1: no.
- 2026-12-27 (session a8e50aac; TASK-354, docs/runs/TASK-354-acceptance.md; decided by: decision agent (A41, A51), D-11668): four more, text only: the launcher.py module docstring does not name the start's "scope:" lines (D-11659 (7) W1); the usage line of cli.py does not say what --by is for scope-review (R1 10); TASK-354 moved lines of cli.py and launcher.py, so these citations of them are moved: specification 4 (launcher.py:2219-2224), specification 7 (launcher.py:2417-2434, :1676-1680, :694; cli.py:742-751, :579-590, :770) and tests/integration/test_writer_files.py :1909 (launcher.py :730), whether each was right before not checked. Blocks v0.1: no.
- 2026-12-27 (session a8e50aac; decided by: decision agent (A41, A51), D-11671): corrected in specifications 4 and 7 (revisions 11 and 42) the citations of cli.py and launcher.py named moved in the entry before this one, whose old line numbers did not point at the cited text at the base of TASK-354 either; and in specifications 2 and 7 the citation of records.py named on 2026-12-26 (now :1052-1054). Still to correct: src/aieos_bootstrap/reverify.py :30 and tests/integration/test_writer_files.py :1909, with a task that changes those files. Status unchanged.
- 2026-12-28 (session 4f6b121c; TASK-368, docs/runs/TASK-368-acceptance.md; decided by: decision agent (A41, A51), D-11840): more points, found by the reviews of TASK-368; no behaviour is wrong. adapter.py :10-:11 speaks of a lease "granted or kept", but adapter.start always opens a new session, so none can be kept through it now (R2 U1). adapter.py :25-:29, t0.py :213 and replay.py :78-:79 name the functions of execute without session_held, so a stand-in for it cannot be passed there. launcher.py :211-:213 does not say clearly which refusal a lease taken between task_view and execute gives. execution.py :118-:121 says that a store "reached through a link" is refused, but a root that is itself a link is accepted (R2 U2), and its list of causes is not complete: a malformed stored time on another task of the session, a lock held past 5 seconds and a root that cannot be encoded refuse too. The next task that changes execution.py takes the point of R2 U2. Text only; Status and Blocks v0.1: no are unchanged.
- 2026-12-28 (session 4f6b121c; TASK-369, docs/runs/TASK-369-acceptance.md; decided by: decision agent (A41, A51), D-11851 and D-11853): done by TASK-369: the comment on step 0 in startup.py (it stood at :399), the usage line of --by in cli.py, and the citations of launcher.py and startup.py in tests/integration/test_writer_files.py. New points, text only. (1) Read, not reproduced (R2 W11): startup.readopt says "the watermark is unchanged" when a step after its append fails, but if the missing submission row of a held-back line was recorded between its read of the state and its append, the writer has moved the watermark with that append (writer.py :861-:876); the answer is a refusal either way. (2) Three sentences can be read in two ways (R2 W8, W9 and W10): limits (11) and (9) of startup.py, and cli.py :76-:77. The next task that changes startup.py or cli.py takes them. Status and Blocks v0.1: no are unchanged.
