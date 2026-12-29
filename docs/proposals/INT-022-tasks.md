# Task contracts proposed for INT-022

Status: proposals, in the order in which they are to be done. Nothing here is approved, and nothing is built. The names TASK-A,
TASK-B and TASK-C are for this file only. The paths in the write sets are proposals too. The acceptance criteria are those of
`docs/proposals/INT-022-specifications.md`.

## TASK-A

```yaml
task: TASK-A
contract_version: v1
task_type: implementation
objective: Read the spending file and check every line, as a module that returns the entries or the list of faults.
traces_to: [REQ-001, SPEC-001.1]
input_state:
  base_commit: set when the task is made
  depends_on: []
  intent_versions: {REQ-001: v1, SPEC-001.1: v1}
write_set: [spend_lines.py, tests/test_spend_lines.py]
read_set: [docs/proposals/INT-022-requirement.md, docs/proposals/INT-022-specifications.md]
forbidden: [".aieos/**", ".github/**", "docs/pre-genesis/measurement-protocol.md"]
constitution: [SEC-001, SEC-002, OPS-003]
acceptance_criteria: [AC1, AC2, AC3, AC4]
capabilities:
  filesystem: {read: [the repository at base_commit], write: [the write_set paths]}
  shell: [python -m unittest]
  network: none
  secrets: deny
  external_side_effects: deny
risk: low, because it is new code of one module that only reads a file, with no data of the person and no effect outside the repository.
autonomy: {max_level: L1}
verification_plan:
  - {gate: G0, check: scope}
  - {gate: G1, check: "test_valid_line_accepted covers AC1"}
  - {gate: G1, check: "test_bad_amount_reported_by_line covers AC2"}
  - {gate: G1, check: "test_bad_day_reported covers AC3"}
  - {gate: G1, check: "test_wrong_field_count_and_empty_purpose covers AC4"}
  - {gate: G3, check: constitution}
exit_conditions:
  success: the module and its tests exist, and the tests of AC1 to AC4 pass
  escalate: [needs_out_of_scope_change, needs_owner_act]
owner_kept_act: false
```

## TASK-B

```yaml
task: TASK-B
contract_version: v1
task_type: implementation
objective: Add the monthly totals per purpose and in all, in exact decimals, as a module that works on the entries of TASK-A.
traces_to: [REQ-001, SPEC-001.2]
input_state:
  base_commit: set when the task is made
  depends_on: [TASK-A]
  intent_versions: {REQ-001: v1, SPEC-001.2: v1}
write_set: [spend_totals.py, tests/test_spend_totals.py]
read_set: [docs/proposals/INT-022-requirement.md, docs/proposals/INT-022-specifications.md, spend_lines.py]
forbidden: [".aieos/**", ".github/**", "docs/pre-genesis/measurement-protocol.md", "spend_lines.py"]
constitution: [SEC-001, SEC-002, OPS-003]
acceptance_criteria: [AC8, AC9, AC10, AC11]
capabilities:
  filesystem: {read: [the repository at base_commit], write: [the write_set paths]}
  shell: [python -m unittest]
  network: none
  secrets: deny
  external_side_effects: deny
risk: medium, because a wrong sum would be believed by the person, so exactness (AC11) must be tested.
autonomy: {max_level: L1}
verification_plan:
  - {gate: G0, check: scope}
  - {gate: G1, check: "test_totals_per_purpose_and_all covers AC8"}
  - {gate: G1, check: "test_only_asked_month_counted covers AC9"}
  - {gate: G1, check: "test_month_without_lines_message covers AC10"}
  - {gate: G1, check: "test_decimal_sum_is_exact covers AC11"}
  - {gate: G3, check: constitution}
exit_conditions:
  success: the module and its tests exist, and the tests of AC8 to AC11 pass
  escalate: [needs_out_of_scope_change, needs_owner_act]
owner_kept_act: false
```

## TASK-C

```yaml
task: TASK-C
contract_version: v1
task_type: implementation
objective: Add the command spend.py that joins the two modules, handles the empty and missing file, the arguments and the exit codes, and leaves the person's file untouched.
traces_to: [REQ-001, SPEC-001.1, SPEC-001.3]
input_state:
  base_commit: set when the task is made
  depends_on: [TASK-A, TASK-B]
  intent_versions: {REQ-001: v1, SPEC-001.1: v1, SPEC-001.3: v1}
write_set: [spend.py, tests/test_spend_command.py]
read_set: [docs/proposals/INT-022-requirement.md, docs/proposals/INT-022-specifications.md, spend_lines.py, spend_totals.py]
forbidden: [".aieos/**", ".github/**", "docs/pre-genesis/measurement-protocol.md", "spend_lines.py", "spend_totals.py"]
constitution: [SEC-001, SEC-002, OPS-003]
acceptance_criteria: [AC5, AC6, AC7, AC12, AC13, AC14]
capabilities:
  filesystem: {read: [the repository at base_commit], write: [the write_set paths]}
  shell: [python -m unittest]
  network: none
  secrets: deny
  external_side_effects: deny
risk: high, because it touches the person's only file, so a bug that wrote to it would destroy their data; AC12 is checked by a hash before and after.
autonomy: {max_level: L1}
verification_plan:
  - {gate: G0, check: scope}
  - {gate: G1, check: "test_no_totals_when_a_line_is_wrong covers AC5"}
  - {gate: G1, check: "test_empty_file_message covers AC6"}
  - {gate: G1, check: "test_missing_file_exit_2_and_not_created covers AC7"}
  - {gate: G1, check: "test_file_hash_unchanged_in_every_run covers AC12"}
  - {gate: G1, check: "test_usage_on_bad_arguments covers AC13"}
  - {gate: G1, check: "test_imports_standard_library_only covers AC14"}
  - {gate: G3, check: constitution}
exit_conditions:
  success: the command and its tests exist, and the tests of AC5, AC6, AC7 and AC12 to AC14 pass
  escalate: [needs_out_of_scope_change, needs_owner_act]
owner_kept_act: false
```

## Which task takes up which criterion

| Criterion | Specification | Task |
|---|---|---|
| AC1 | SPEC-001.1 | TASK-A |
| AC2 | SPEC-001.1 | TASK-A |
| AC3 | SPEC-001.1 | TASK-A |
| AC4 | SPEC-001.1 | TASK-A |
| AC5 | SPEC-001.1 | TASK-C |
| AC6 | SPEC-001.1 | TASK-C |
| AC7 | SPEC-001.1 | TASK-C |
| AC8 | SPEC-001.2 | TASK-B |
| AC9 | SPEC-001.2 | TASK-B |
| AC10 | SPEC-001.2 | TASK-B |
| AC11 | SPEC-001.2 | TASK-B |
| AC12 | SPEC-001.3 | TASK-C |
| AC13 | SPEC-001.3 | TASK-C |
| AC14 | SPEC-001.3 | TASK-C |
