# L-0055: Check a decision's replacement text or citation against the code or source it describes before it is applied

Rule: When a decision supplies exact replacement text or a citation for a document, the request that applies it names, for each claim in it, the line of code or of the cited source that the claim rests on, and reads that line before the text is applied. A decision's text is not a verified fact.

- Status: active
- Category: accuracy
- Binding: record only. Related: L-0021, L-0039, L-0053; decisions D-8269, D-8274.

## Pattern
In TASK-191 the section 10 note of docs/specs/conformance-files.md carried a sentence that said the governor's derivation uses the changed paths "only to decide whether the change touches a path outside the governor's four fixed open folders". It was the replacement text of a decision (D-8257 F2), and the contract copied it (AC1). It is not true: governor.py :587-603 derives the risk class from the changed paths, and :657-661 passes that class, with the allowance `auto_accept`, into the autonomy input. The first review of the task commit found it; it cost a second public commit. The second commit then cited constitution INV-011 for all the statuses (D-8269 T2, a decision's text applied word for word); INV-011 (constitution.md :79) requires a pinned read only for the C13 status. The second review found that; it cost a third public commit.

## Occurrences
- 2026-12-02 (../History/2026-12/2026-12-02-1700-m8-stage-8-task-191-conformance-files-revision-13-and-the-autonomy-docstring-landed-bd47a24b.md, session bd47a24b; D-8257 F2, found at D-8268 and ruled at D-8269; the decision agent's text, applied by me unread against the code): the sentence on the changed paths.
- 2026-12-02 (the same page; D-8269 T2, found at D-8273 and ruled at D-8274; the decision agent's text, applied by me unread against the source): the citation of INV-011 for P-CRED and CI_CLASS_VERIFIED.

## Why it happens
A decision's text arrives with authority, so the request that applies it checks the form and the bytes (the diff, the hash, the line count) and not the claims. The reviews found both defects, not the checks of the worker.

## Prevention and detection
- A request that applies a text a decision supplied names, for each claim, the code or source line it rests on, and shows that line.
- A citation is read at its source for what it is cited for (the section says it, not only mentions the subject).
- When a text is supplied by a decision, the request says so and does not call the text verified.
- A review prompt asks whether each cited source states what it is cited for (done for the third review of TASK-191, which found no such defect).
