# DEF-0197: The wording of the docstring of autonomy.py (Reading R1 and the header) says more or less than the code does after TASK-256, and a line in __init__.py says the function has no caller

- Status: closed (done; 2026-12-11, by the clean-up task TASK-281, the commit 02c0a203b0a45df94d9159f476086b89e7911aad on main; the acceptance text docs/runs/TASK-281-acceptance.md, decided at D-10058; landed at D-10060)
- Opened: 2026-12-08 (decision D-9627 Part B and D-9630)
- Deferred by: decision agent (A41, A51), D-9627 and D-9630
- Decision group: A (a wording change in a docstring and a comment; no behaviour changes)
- Blocks v0.1: no (proposed by the decision that approves this item: the wording does not change what the function does, and the draft status of the Genesis texts is stated in the commit message and the acceptance)
- Scheduled in: none; it joins the next change of src/aieos_bootstrap/autonomy.py or of src/aieos_bootstrap/__init__.py

## What
Five wording points that the two reviews of TASK-256 left, and one stale line:
- the module header of autonomy.py still cites "specification 4 section 9", whose lines 94 and 114 still name C13, and the removed sentence "stricter than specification 4 section 9" was the only place saying how the function differs from it;
- the draft note in Reading R1 names INV-011 revision 5 and assurance-model.md section 6 revision 6 but not governor-spec.md revision 7, and "drafts when this reading was written" does not say that the texts are not in force now;
- Reading R1 says the owner "removed it from L2 and from auto-accept" although the code has no L2 check of its own;
- two test docstrings say "any value" for 11 and 5 sample values;
- src/aieos_bootstrap/__init__.py:86 says "it has no caller" although governor.py calls the function (stale before TASK-256).

If this is not done: a reader of the docstring may think the function agrees with specification 4 on C13, or that the Genesis texts are in force; the behaviour is right.

## Why deferred
The bytes of TASK-256 are pinned by its contract (AC6); a wording fix needs its own trial and contract, and nothing depends on it.

## Resume when
At the next change of autonomy.py, or when the owner ratifies the Genesis amendment version 6 (then the draft note becomes a fact), or when the specification 4 lines 94 and 114 are changed.

## Depends on
DEF-0132; A99; the Genesis amendment version 6 (draft); specification 4 lines 94 and 114.

## Log
- 2026-12-08: opened, in the records commit of TASK-256.
- 2026-12-08 (session 3f15befe; decided by: decision agent (A41, A51), D-9650): A102 ratified the Genesis amendment version 7; the docstring wording points of this item are unchanged and still open; the draft notes in the docstring that call the amendments drafts become out of date by the ratification (they say "drafts when this reading was written"), which the next change of autonomy.py corrects. Status and Blocks v0.1 are unchanged.
- 2026-12-09 (session 3f15befe; TASK-257, docs/runs/TASK-257-acceptance.md; decided by: decision agent (A41, A51), D-9673 and D-9675): TASK-257 changed src/aieos_bootstrap/autonomy.py (the branch "risk above medium" and the docstring item and Reading R1 around it) and did not correct the two texts of this item: __init__.py:84-86 still says that the function has no caller, and the docstring still calls the Genesis texts "drafts when this reading was written" although they are ratified (A102). Both remain; the next contract that writes autonomy.py or __init__.py lists this item in its touch list and serves it. Status unchanged.
- 2026-12-11 (session a8e50aac; TASK-281, task commit 02c0a203b0a45df94d9159f476086b89e7911aad, accepted at D-10058 after the reviews of D-10057 and landed on main at D-10060, docs/runs/TASK-281-acceptance.md; decided by: decision agent (A41, A51), D-10058): closed as done. Done by TASK-281: Reading R1 of src/aieos_bootstrap/autonomy.py now says that C13 is no condition because the owner dropped it on 2026-12-08 (DM row A99), that the Genesis texts that first stated this were ratified on 2026-12-08 (DM row A102, governor-spec.md revision 7 named), and how the function differs from specification 4 section 9 revision 6 (DM row F144), and "drafts when this reading was written" and "removed it from L2" are gone (points 1 to 3); the docstrings of pick and test_c13_changes_nothing in tests/property/test_autonomy_properties.py name the values they draw (point 4); src/aieos_bootstrap/__init__.py :86 says "its one caller is governor.py (TASK-190)" (point 5). The Log lines of 2026-12-08 and 2026-12-09 are served. Line 1 of autonomy.py still cites specification 4 section 9 without its revision (limit (a) of the acceptance). It counts toward batch 13's rise (revision 19's order): 2 -> 1.
