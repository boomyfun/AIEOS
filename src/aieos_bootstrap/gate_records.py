"""The gate maker (task TASK-150; BT2 of DEF-0136, option (A) of D-6770): a pure function that turns the step
conclusions of ONE CI run on ONE commit into gate-result records that the governor counts for a task, honestly. A gate
gets a "pass" record only when every check that the plan names for that gate is covered by CI evidence that is present
and concluded and passed, and a "fail" record when a covered check failed (the rules below); an entry that is not
covered is never turned into a record and is reported as uncovered.

``gate_records(task_id, commit, intent_versions, plan, steps, check_map, recorder, run_id=None)`` returns a mapping with exactly the
keys records (a list of mappings), uncovered (a list of mappings with the keys gate, check and detail) and error (None,
or a short text for a malformed argument or for an internal fault, which this function reports with the same kind of
text, in which case records and uncovered are both empty). It starts no process,
opens no file, reads no clock and no network; it imports the standard library only (hashlib and re). It never raises an
Exception; a BaseException that is not an Exception passes through.

The arguments are checked first, each failure is an error and no record: task_id is TASK- and digits; commit is 40
lowercase hexadecimal characters; intent_versions is a non-empty dict from a non-empty str to v and digits; plan is a
non-empty list of dicts with exactly the keys gate (G and digits) and check (a non-empty str); steps is a list of dicts
with the keys name (a non-empty str) and conclusion (a str or None) and at most job_id and number (each an int above
zero), the step conclusions of the CI run as data; check_map is a dict from a non-empty str to a non-empty list of
non-empty str (the exact step names that are evidence of that check); recorder is a non-empty str; run_id (the last,
optional argument) is None or an int above zero.

The matching is by CHECK, not only by gate. The plan's entries are grouped by gate in the order of the plan and every
entry is evaluated. An entry whose check has no entry in check_map is uncovered ("no CI step is evidence of this
check"), so a caller cannot turn the steps of another check into a pass for a check the map does not name. Otherwise
every step name the map gives for the check must occur in steps exactly once (absent: uncovered, "step not present";
twice or more: uncovered, "step named more than once"); when each is present once, a conclusion other than "success"
and "failure" makes the entry uncovered ("conclusion is neither success nor failure"); otherwise the entry is covered,
"fail" when a step concluded "failure" and "pass" when all concluded "success". A gate gets at most one record: "fail"
when at least one of its entries is covered and failed (an uncovered entry of it is still listed), "pass" only when
every entry of it is covered and passed, otherwise none. A "fail" therefore comes only from a check whose mapped steps
are all present exactly once and concluded, never from a missing, duplicated or skipped step.

The record of a gate has exactly the keys record_id, fact_kind, source_class, recorder, subject, commit,
intent_versions, gate and outcome, and the key ci_run when the next paragraph says so. Its record_id is the SHA-256 of
the four texts "ci-gate", the task, the commit and the gate joined by LF (a form different from reconcile's "ci-rule" id,
so the two cannot collide).

The ci_run key (task TASK-195; specification 2 section 6.2 :151): ``gate_records`` and ``type_records`` take an optional
last argument run_id (None or a positive integer), and each step may carry the optional keys job_id and number (each a
positive integer: the job's databaseId and the step's number of the saved run view). A record gets the key ci_run
{run_id, job_id, step} when and only when run_id is given and every step that the record rests on (every step that the
check map names for the covered entries of the gate; for a type record the one mapped step) carries a job id and
a number. The step it names is the one with the LOWEST number, then the lowest job id, among those rested-on steps whose
conclusion is the one the outcome names (success for pass, failure for fail); the three values are the decimal text of
the positive integer. With no run_id, or with a step that lacks either key, the record is byte for byte the record
of before; the record_id formulas do not change. The key is the writer's statement, recorded and not checked by this
module (spec-02 section 6.2, the key ci_run); the derived-channel check of evaluation judges it. A record made again with
nothing changed but the run id or the optional keys of the steps has the same record_id and differs from the first one at
most by this key: when the first one is in the log, the guard of the evaluation (in eval_inputs) lists an equal record in
already_in_log, and a different one is the caller's conflict, as for any differing record.

DEFAULT_CHECK_MAP names the CI steps of the workflow at the base for the checks scope, build, lint and constitution. The
entry constitution holds seven steps of the constitution gate (spec-04 section 2), in the workflow's order (decision-matrix
row A82). Three other steps are left out: "SEC-003 record (changes under .github/)" and "GOV-003 evaluator paths (reports
an evaluator change)" only report and never fail, so counting them as passed would be false, and "GOV-003 evaluator lists
equal" is not among the steps that spec-04 section 2 gives to the gate. The map has no entry for review or tests: a plan
entry with either check stays uncovered. The maker reads no CI run and appends nothing: the caller gives the steps and
takes the records.

The limit of the constitution gate: its CI steps do not check the run-made contract's AC1 (the change does what the intent
states), nor the path part of its AC2 (G0 scope checks that), nor the forms of a drafting task's proposals (row A108;
its reviews judge them). Each of the seven steps checks only what its own workflow text says, with the limits that text
states (SEC-002 does not check account names; INV-010 replay recomputes a decision.acceptance record only with the
pinned governor hash and fails it without; deterministic_rule is an accident filter; OPS-003 pattern rules checks only
effect labels and three named words; bandit skips named rules for named files and for tests). Of a drafting task's
proposals INV-010, OPS-003 and bandit read nothing. The run-made AC1 is judged by the decision agent's review while the
task is in review (row A82). Passing gates alone do not meet the evidence profile of a run-made low task or of a
drafting task, so the governor still answers INSUFFICIENT_EVIDENCE for it (TASK-164, AC7; TASK-375, AC3).

type_records(task_id, commit, intent_versions, wanted, steps, recorder, run_id=None) (task TASK-165; DEF-0159 part A) makes
the evidence records of seven types for the wanted (dimension, evidence type) pairs from the same step conclusions:
build, lint, unit_test, integration_test, property_test, deterministic_rule and static_security_analysis (the last five
from specification 2 revision 38, DEF-0267). wanted is a list of dicts with exactly the keys dimension (a non-empty text
that UTF-8 can encode) and evidence_type (one of the seven); the other arguments, the optional run_id included, are
checked as for gate_records. It returns a mapping with exactly the keys records and error. For each pair, in order, a
repeated pair once, one record is made when every step of the check of the type's name occurs exactly once and concluded
success or failure (outcome fail when one failed), and none otherwise; the steps of build and lint are those
DEFAULT_CHECK_MAP names, the step of each other type the one _TYPE_STEPS names. The record has no gate key; it has
evidence_type and dimension, and its record_id is the SHA-256 of "ci-type", the task, the commit, the type and the
dimension joined by LF, the dimension last because it alone may hold a LF. Limits: a build record is the conclusion of
the step "G1 build" (compileall -q over src and tests: the files compile, and nothing more) and a lint record that of the
lint step (pyflakes with its default checks over src and tests), so neither checks a change outside src and tests, such
as a docs change. A record of a test type is the conclusion of the step that runs the tests of the head itself: it does
not show that a test covers the change, and code of the head can make the step succeed and write its log (DEF-0162;
ci_evidence refuses a log that does not show that tests ran). One step can meet the property_test entries of
several articles, by type only: it does not show that a property concerns the invariant. The step of a deterministic_rule
or static_security_analysis record checks only what its own workflow text says. On a ref other than main the steps of all
seven types conclude success in a run that has no task (ci_evidence refuses such a run); on a push to main they
run. The CI class rests on the steps the caller gives; a type outside the seven is not made, so an entry of another CI
type stays unmet; the record_id binds neither the outcome nor the intent versions; the governor counts a record in the
log of the CI source class with that type under that dimension, this one or another, only under the conditions that the
docstring of ci_evidence states (the commit, the intent versions and the derived-channel check of evaluation), and
whoever writes the log is trusted; this module is on EVIDENCE_DEFINING_PATHS (evaluation_policy.py). A gate record
satisfies no entry of a type, since it carries no evidence_type and no dimension.

What the caller owes (the limits of this function): (1) the arguments are plain data, as loaded from JSON; an object of
a subclass whose methods lie or change between two reads is outside the guarantee. (2) The plan entries are given
without their optional args key: an entry with any key other than gate and check makes the whole call an error. (3) The
steps are those of the CI run on the given commit; the function cannot check that, and it stamps the CI source class on
what it is given. (4) Of the steps that the default map names, the task detection and scope steps also conclude as
success in a run that has NO task, on any ref, where each prints a note and exits 0. The build step, the lint step and
three constitution steps (deterministic_rule, OPS-003 pattern rules, static_security_analysis) do so on a ref other than
main; on a push to main they run, deterministic_rule checking no changed path there (except in the case that revision 50
of the workflow names: main was moved back before the run fetched it). The other four constitution steps run their
checks on every push (ci_evidence refuses a run whose detect step says no task).
The caller must give steps only of a run whose detect step names this task. (5) The record_id binds the task, the commit and the gate,
not the outcome or the intent versions: a rerun gives the same id, which the governor refuses within one request.
(6) DEFAULT_CHECK_MAP is one shared module dict, not copied by the function; callers do not change it.
"""
import hashlib
import re

_TASK = re.compile(r'TASK-[0-9]+')
_COMMIT = re.compile(r'[0-9a-f]{40}')
_VERSION = re.compile(r'v[0-9]+')
_GATE = re.compile(r'G[0-9]+')

DEFAULT_CHECK_MAP = {
    'scope': ['G0 task detection (the contract commit on main)', 'G0 scope (V0)'],
    'build': ['G1 build'],
    'lint': ['lint (pyflakes 4.0.3, pinned by version and hash)'],
    'constitution': [
        "SEC-001 secret scan (tip tree; every commit's message, file names and added lines)",
        "SEC-002 pattern rules (every commit's added lines)",
        'OPS-002 owner-kept paths',
        'INV-010 replay',
        'deterministic_rule (INV-001, INV-002, INV-004)',
        'OPS-003 pattern rules',
        'static_security_analysis (bandit, every package pinned by version and hash)',
    ],
}

# The workflow step that runs each evidence type that rule (E) adds to build and lint (specification 2 revision 38).
_TYPE_STEPS = {
    'unit_test': 'unit_test',
    'integration_test': 'integration_test',
    'property_test': 'property_test',
    'deterministic_rule': 'deterministic_rule (INV-001, INV-002, INV-004)',
    'static_security_analysis': 'static_security_analysis (bandit, every package pinned by version and hash)',
}

_NO_STEP_FOR_CHECK = 'no CI step is evidence of this check'
_ABSENT = 'step not present'
_REPEATED = 'step named more than once'
_NOT_CONCLUDED = 'conclusion is neither success nor failure'

_PLAN_KEYS = frozenset({'gate', 'check'})
_STEP_KEYS = frozenset({'name', 'conclusion'})
_STEP_OPTIONAL = frozenset({'job_id', 'number'})


def _result(records, uncovered, error):
    return {'records': records, 'uncovered': uncovered, 'error': error}


def _text(value):
    return isinstance(value, str) and value != ''


def _positive(value):
    return type(value) is int and value > 0


def _located(steps):
    """{name: [(job_id, number)]} for the steps given, a missing key as None, in the order of the steps."""
    where = {}
    for step in steps:
        where.setdefault(step['name'], []).append((step.get('job_id'), step.get('number')))
    return where


def _ci_run(run_id, names, where, seen, wanted):
    """The ci_run value for a record that rests on the steps named by ``names`` (each present once, concluded), or None.
    It needs the run id and the job id and the step number of EVERY one of the steps; the step it names is the one with the
    lowest number (then the lowest job id) among those whose conclusion is ``wanted``. Each value is the decimal text of
    the positive integer."""
    if run_id is None or not names:
        return None
    best = None
    for name in names:
        job_id, number = where[name][0]
        if job_id is None or number is None:
            return None
        if seen[name][0] == wanted:
            key = (number, job_id)
            if best is None or key < best:
                best = key
    if best is None:
        return None
    return {'run_id': str(run_id), 'job_id': str(best[1]), 'step': str(best[0])}


def _argument_error(task_id, commit, intent_versions, plan, steps, check_map, recorder, run_id=None):
    """The first malformed argument as a short text, or None."""
    if not isinstance(task_id, str) or _TASK.fullmatch(task_id) is None:
        return 'task_id is not TASK- and digits'
    if not isinstance(commit, str) or _COMMIT.fullmatch(commit) is None:
        return 'commit is not 40 lowercase hexadecimal characters'
    if not isinstance(intent_versions, dict) or not intent_versions:
        return 'intent_versions is not a non-empty mapping'
    for key, value in intent_versions.items():
        if not _text(key) or not isinstance(value, str) or _VERSION.fullmatch(value) is None:
            return 'intent_versions holds an entry that is not a non-empty name and v and digits'
    if not isinstance(plan, list) or not plan:
        return 'plan is not a non-empty list'
    for entry in plan:
        if not isinstance(entry, dict) or set(entry) != _PLAN_KEYS:
            return 'a plan entry is not a mapping with exactly the keys gate and check'
        if not isinstance(entry['gate'], str) or _GATE.fullmatch(entry['gate']) is None:
            return 'a plan entry has a gate that is not G and digits'
        if not _text(entry['check']):
            return 'a plan entry has a check that is not a non-empty text'
    if not isinstance(steps, list):
        return 'steps is not a list'
    for step in steps:
        if not isinstance(step, dict) or not _STEP_KEYS <= set(step) or set(step) - _STEP_KEYS - _STEP_OPTIONAL:
            return 'a step is not a mapping with the keys name and conclusion and at most job_id and number'
        if not _text(step['name']):
            return 'a step has a name that is not a non-empty text'
        if step['conclusion'] is not None and not isinstance(step['conclusion'], str):
            return 'a step has a conclusion that is neither a text nor None'
        for key in _STEP_OPTIONAL:
            if key in step and not _positive(step[key]):
                return 'a step has a %s that is not an integer above zero' % key
    if not isinstance(check_map, dict):
        return 'check_map is not a mapping'
    for check, names in check_map.items():
        if not _text(check) or not isinstance(names, list) or not names or not all(_text(n) for n in names):
            return 'check_map holds an entry that is not a non-empty check and a non-empty list of step names'
    if not _text(recorder):
        return 'recorder is not a non-empty text'
    if run_id is not None and not _positive(run_id):
        return 'run_id is neither None nor an integer above zero'
    return None


def _entry(check, check_map, seen):
    """One plan entry: ('uncovered', detail) or ('covered', 'pass' or 'fail'). ``seen`` maps a step name to the list
    of its conclusions."""
    names = check_map.get(check)
    if names is None:
        return 'uncovered', _NO_STEP_FOR_CHECK
    for name in names:
        found = len(seen.get(name, ()))
        if found == 0:
            return 'uncovered', _ABSENT
        if found > 1:
            return 'uncovered', _REPEATED
    conclusions = [seen[name][0] for name in names]
    if any(c not in ('success', 'failure') for c in conclusions):
        return 'uncovered', _NOT_CONCLUDED
    return 'covered', 'fail' if 'failure' in conclusions else 'pass'


_TYPES = ('build', 'lint') + tuple(_TYPE_STEPS)
_WANTED_KEYS = frozenset({'dimension', 'evidence_type'})


def _type_map():
    """{type: step names} of the seven types: build and lint from DEFAULT_CHECK_MAP as it is at the call, the other five
    from _TYPE_STEPS."""
    found = {kind: DEFAULT_CHECK_MAP[kind] for kind in ('build', 'lint')}
    found.update({kind: [name] for kind, name in _TYPE_STEPS.items()})
    return found


def _wanted_error(wanted):
    """The first malformed entry of wanted as a short text, or None."""
    if not isinstance(wanted, list):
        return 'wanted is not a list'
    for item in wanted:
        if not isinstance(item, dict) or set(item) != _WANTED_KEYS:
            return 'a wanted entry is not a mapping with exactly the keys dimension and evidence_type'
        if not _text(item['dimension']):
            return 'a wanted entry has a dimension that is not a non-empty text'
        try:
            item['dimension'].encode('utf-8')
        except UnicodeEncodeError:
            return 'a wanted entry has a dimension that UTF-8 cannot encode'
        if not isinstance(item['evidence_type'], str) or item['evidence_type'] not in _TYPES:
            return 'a wanted entry has an evidence_type that is not one of ' + ', '.join(_TYPES)
    return None


def type_records(task_id, commit, intent_versions, wanted, steps, recorder, run_id=None):
    """The evidence records of one CI run for the wanted (dimension, evidence type) pairs, of the seven types of _TYPES."""
    try:
        error = _argument_error(task_id, commit, intent_versions, [{'gate': 'G0', 'check': 'scope'}], steps,
                                DEFAULT_CHECK_MAP, recorder, run_id)
        if error is None:
            error = _wanted_error(wanted)
        if error is not None:
            return {'records': [], 'error': error}
        seen = {}
        for step in steps:
            seen.setdefault(step['name'], []).append(step['conclusion'])
        where = _located(steps)
        names = _type_map()
        records, done = [], set()
        for item in wanted:
            kind, dimension = item['evidence_type'], item['dimension']
            if (kind, dimension) in done:
                continue
            done.add((kind, dimension))
            state, outcome = _entry(kind, names, seen)
            if state != 'covered':
                continue
            ident = hashlib.sha256('\n'.join(('ci-type', task_id, commit, kind, dimension)).encode('utf-8')).hexdigest()
            records.append({
                'record_id': ident, 'fact_kind': 'observation', 'source_class': 'deterministic_tool_external_ci',
                'recorder': recorder, 'subject': task_id, 'commit': commit,
                'intent_versions': dict(intent_versions), 'evidence_type': kind, 'dimension': dimension,
                'outcome': outcome})
            ci_run = _ci_run(run_id, names[kind], where, seen, 'success' if outcome == 'pass' else 'failure')
            if ci_run is not None:
                records[-1]['ci_run'] = ci_run
        return {'records': records, 'error': None}
    except Exception as exc:
        return {'records': [], 'error': 'an argument could not be read: ' + type(exc).__name__}


def gate_records(task_id, commit, intent_versions, plan, steps, check_map, recorder, run_id=None):
    """The gate-result records of one CI run for one task and commit, and the entries that stay uncovered."""
    try:
        error = _argument_error(task_id, commit, intent_versions, plan, steps, check_map, recorder, run_id)
        if error is not None:
            return _result([], [], error)
        seen = {}
        for step in steps:
            seen.setdefault(step['name'], []).append(step['conclusion'])
        where = _located(steps)
        order, by_gate = [], {}
        for item in plan:
            if item['gate'] not in by_gate:
                order.append(item['gate'])
                by_gate[item['gate']] = []
            by_gate[item['gate']].append(item['check'])
        records, uncovered = [], []
        for gate in order:
            outcomes, open_entries, rests_on = [], 0, []
            for check in by_gate[gate]:
                state, value = _entry(check, check_map, seen)
                if state == 'uncovered':
                    open_entries += 1
                    uncovered.append({'gate': gate, 'check': check, 'detail': value})
                else:
                    outcomes.append(value)
                    rests_on.extend(check_map[check])
            if 'fail' in outcomes:
                outcome = 'fail'
            elif open_entries == 0:
                outcome = 'pass'
            else:
                continue
            ident = hashlib.sha256('\n'.join(('ci-gate', task_id, commit, gate)).encode('utf-8')).hexdigest()
            records.append({
                'record_id': ident, 'fact_kind': 'observation', 'source_class': 'deterministic_tool_external_ci',
                'recorder': recorder, 'subject': task_id, 'commit': commit,
                'intent_versions': dict(intent_versions), 'gate': gate, 'outcome': outcome})
            ci_run = _ci_run(run_id, rests_on, where, seen, 'success' if outcome == 'pass' else 'failure')
            if ci_run is not None:
                records[-1]['ci_run'] = ci_run
        return _result(records, uncovered, None)
    except Exception as exc:
        return _result([], [], 'an argument could not be read: ' + type(exc).__name__)
