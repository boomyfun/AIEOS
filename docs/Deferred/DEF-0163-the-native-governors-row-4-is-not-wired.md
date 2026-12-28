# DEF-0163: the native governor's row 4 is not wired

- Status: open
- Opened: 2026-12-02 (../History/2026-12/2026-12-02-1400-m8-stage-8-task-190-genesis-v5-and-the-governor-landed-def-0132-step-2-done-bd47a24b.md)
- Deferred by: decision agent (A41, A51), D-8245 C2 (f) and D-8251 C2 (the open limits of TASK-190)
- Decision group: A
- Blocks v0.1: no (ruled by D-8252: the native ports are an advisory shadow, aieos-native.yml :15-16; the concept's v0.1 list does not name a native governor; the self-build runs the Python governor, which has row 4 since TASK-190)
- Scheduled in: v0.2 or later (concept section 16), with the stage that ports the governor to the native build: the native ports are an advisory shadow

## What
TASK-190 wired row 4 of the governor in the Python governor (`autonomy_allowed`, the inverted open list of four folders). The native Go governor refuses any input that holds `autonomy_allowed` (native/go/governor/governor.go :33-35 holds its list of input keys, :159-163 refuses inputs that are not exactly those keys) and keeps `levelAtLeastL2 = false` (:22, :737), so its row 4 never applies. D-8224 (:82) ruled, verbatim: "before any level above L2, or any allowance for high risk, becomes expressible, native/** and bench/** re-enter the floor or the isolation rule is revisited." As the decision agent's reading after the inversion of the floor in D-8227: those folders touch without being named, so the sentence means that they are re-read against the isolation rule. The bench ports bench/ts, bench/rust and bench/go and docs/plan/bench-port-brief.md still name the first governor version. If a native port is used as the product's governor before this is done, it accepts or refuses differently from the Python governor on any input that reaches row 4.

If this is not done: the two governors disagree on a row-4 input.

## Why deferred
TASK-190 is the Python governor's change; the ports are separate modules with their own tests (D-8224).

## Resume when
When a native governor port is chosen as the product's governor, or the stage that ports it starts.

## Depends on
TASK-190; DEF-0132 (step 3); the native ports and the bench ports named in D-8224.

## Log
- 2026-12-02: opened, in the records commit of TASK-190.
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11884 (3) and D-11894): read whole for the M8 exit review; "Scheduled in" is changed (it read "the stage that ports the governor to the native build (master plan), after DEF-0132 step 3"). Status, Blocks v0.1 and Resume when are unchanged.
