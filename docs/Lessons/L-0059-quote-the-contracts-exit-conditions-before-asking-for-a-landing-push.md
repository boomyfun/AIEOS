# L-0059: Quote the contract's exit conditions before asking for a landing push

Rule: Before requesting a landing push, quote the contract's exit_conditions success clause in the request and show that every act it requires before landing is done; the push decision checks that quote.

- Status: active
- Category: governance
- Binding: record only. Related: L-0001, L-0053; decisions D-8756, D-8757, D-8758.

## Pattern
The worker built the order of the remaining steps from memory of earlier tasks and the pushes' own rules, not from the contract of the task at hand. Each push decision checked the push's mechanics, not the contract's order.

## Occurrences
- 2026-12-04 (../History/2026-12/2026-12-04-2300-m8-stage-8-task-208-the-run-template-read-set-landed-3f15befe.md, session 3f15befe; D-8758; mine, and the decision agent's by its own statement): the TASK-208 commit was pushed to main (D-8757) before its acceptance, although the contract's exit condition asks for the acceptance before any landing step.
- 2026-12-08 (session 3f15befe; D-9541; mine): the landing request of TASK-250 did not quote the contract's success clause, and the decision did not ask for it. Every act the clause requires before landing was done (the three reviews and the property tests bound to the commit, the acceptance D-9540, the aieos-checks run of the accepted commit), so nothing was landed out of order.

## Why it happens
The exit condition is one long sentence at the end of a long contract, read when the contract is approved and not when the steps are ordered.

## Prevention and detection
- Copy the success clause into every landing request and tick each act with its evidence.
- Order: reviews, acceptance, landing push, records.
