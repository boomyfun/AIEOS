"""The evaluation path of gov-AIEOS (task TASK-027; specification 1 section 5.1; specification 2 sections 2, 6.1, 6.3,
6.4 and 6.5; governor-spec.md sections 3 and 4; DEF-0030): the last named piece of the core's caller.

``evaluate_task(root, repo, task_id, contract_bytes, declared, values, extra_records, recorder, now)`` evaluates one
task in VERIFYING (after its task.submitted) or in IN_REVIEW (re-evaluation):

1. Arguments (AC1): every argument is checked before anything is read; a wrong one gives a refusal result.
2. The log (AC2): read through writer.read_log and checked by records.check_log; from the task's own events after its
   last task.approved: the state (VERIFYING after a task.submitted; the next_task_state of a decision.acceptance, which
   sets nothing when it is absent, null or equal to the state already set: erratum E1 to AC2, decision D-636;
   specification 1 section 5.1, a decision that keeps the task IN_REVIEW changes nothing), the state-setting event,
   the evaluated commit (the last task.submitted's commit) and the retries used (the decision.acceptance events with
   next_task_state REWORK, also one that keeps it, specification 1 line 73). Any other "task." event after the approval
   leaves a state this path does not evaluate, so it is a refusal.
3. The contract (AC3): the caller's bytes must hash to the approved contract_hash; task_content_hash is the SHA-256 of
   those bytes, one LF and the evaluated commit id (specification 2 section 2).
4. The task's commits (AC4, decisions D-633 point 5 and D-634): walked back from the evaluated commit through
   gitread.run, each read once with "cat-file -p" and parsed by gitread.parse_commit (the walk keeps the bytes it
   read, so step 5 does not read a commit again). A commit belongs to the task
   when its message has a body and recovery.trailers names the task with no finding (DEF-0052 F6). A trailer finding,
   or this task's AIEOS-Task line in a message with no body, refuses; a merge among the task's commits refuses; the
   walk ends at the first
   commit whose trailers give no finding and name no task or another task, or after a commit with no parent.
5. The changed paths (AC5): a path under the project-state directory refuses with reason "git" (task TASK-348). They
   are the union of the paths each task commit changes against its first parent, read with the
   pinned diff-tree form and parsed by gitread.parse_paths. Since task TASK-192 (DEF-0164) each path is also checked
   against the trees of the commit and of its first parent, read through the same ``read``: a commit with "cat-file -p
   <id>" and, since DEF-0166, a tree with the raw form "cat-file tree <id>", so no name is quoted; because that form
   follows a commit or tag id to its tree, an id is read as a tree only after "cat-file -t <id>" answered "tree".
   The path must be
   found, by exact name, on at least one side, and on each side where it is found be a regular file, mode 100644 or
   100755. A symlink (120000), a gitlink (160000), a folder (040000), a component that is not a folder, a path found on
   neither side, a tree entry that is out of form or a name listed twice, an id read as a tree that is not a tree and a
   tree whose type or content cannot be read
   refuse with reason "git" (the finding of a non-regular entry names the commit, the path, the side and the mode; the
   others name the commit and the path, or the tree); a commit with two parents refuses with "merge" as
   before (checked per commit as the loop reaches it). Each object is read once
   per call, a tree as its type and then its content (the commits the walk of AC4 read are
   passed on, not read again), and more than MAX_OBJECT_READS (512) objects refuse with reason "bound".
6. The inputs (AC6): values["changed_paths"] must be a list equal to that union; governor.derive_inputs is given a copy
   of values holding the computed list, so no object of the caller's stands for the paths, and its contract
   mapping is a copy whose owner_kept_act is bound to the contract bytes (the Limits section, task TASK-128); the request
   is specification 2 section 6.5's.
7. The records (AC7; task TASK-053 AC1): the task's record.added and violation.detected payloads in log order, over
   the whole log, then extra_records; a record that records.check_record finds out of form, or whose record_id an
   earlier kept record has, is left out with a finding. A violation.detected payload is an observation with outcome
   blocking and blocking_kind violation, so the governor's row 1 gives REJECT (task TASK-053 AC2). A record left out
   whose outcome is 'blocking' refuses the evaluation with reason "records" (task TASK-054 AC1; decision D-1027,
   form (ii)), unless its record_id equals that of an earlier kept record whose outcome is 'blocking' with the same
   blocking_kind and the same subject (erratum E1 to AC1, decision D-1035: that one then already blocks for the same
   subject with the same kind); the findings hold those of the records left out and one per such record, naming its
   record_id (or, when it has none, its position, counted from 1 over the log's records and then extra_records) and
   its source; nothing is appended and governor.evaluate is not called. A record that records.check_record finds in
   form, whose outcome is 'fail' and which is left out for a record_id an earlier kept record has, refuses the
   evaluation with reason "records" in the same way (task TASK-055 AC1; decision D-1040), unless it equals that kept
   record as a whole mapping (the governor then sees the same record): so a 'pass' record then a 'fail' record with
   one record_id refuses, and a 'fail' then a 'pass' goes on (the fail is kept and the governor sees it).
8. The decision (AC7, AC8): governor.evaluate is called once and its record, an error record included, is appended
   once as decision.acceptance through writer.append_event, with no fencing token, under an event id derived from the
   task, the state-setting event and the kept record ids, so a rerun while the task is still evaluable gives
   "duplicate" (AC9) when it computes an equal record, and is refused by the writer when it computes another (the
   Limits section); after a REJECT the rerun is refused with reason "state" (task TASK-053, erratum E1 to its AC2). Where the
   values hold levels (task TASK-366), a status CI_CLASS_VERIFIED in the values is removed, the inputs are derived a
   second time with it when the CI answers named by ci_read_in_run carry the CI records of the evaluated commit, and the
   record holds ci_read_in_run, its record_id computed again over it.
9. The derived-channel check (task TASK-201; specification 2 section 10 point 11; DEF-0051), between steps 7 and 8:
   derived_facts builds the facts from the log's events and the contract's verification_plan, derived_channel judges the
   kept records (those of the log with their event envelopes, those of extra_records with none), and the governor reads a
   lowered record as agent_declared with no ci_run and no held_acceptance (task TASK-241); a kept record with no result
   of the check is lowered too. A record
   whose outcome is fail or blocking keeps its stated class, and
   a ci_fetch or held_decision record is not lowered (it is evidence of no requirement and would fail its own form). A record of
   class decision_agent or same_lineage_review that keeps its class with a decision_ref gives a finding that its standing
   is advisory (task TASK-203; specification 2 section 10 point 11). Each lowering, each
   kept fail or blocking record the check would lower and each finding of the facts is a finding of the result. The check
   changes no log line, no kept record id and so no event id. The contract reader is imported inside the step only,
   because it imports the Resume Check; contract bytes it refuses give a finding and an empty plan, so no record bound by
   a gate keeps its class.

The result (AC11) is a mapping with exactly the keys result ("evaluated", "duplicate" or "refused"), reason, findings,
event_id, changed_paths, decision and next_task_state. A refusal's reason is one of argument, log, state, contract,
git, merge, bound, values, governor, store and records (the last added by task TASK-054), which task TASK-055 also
uses. An exception raised by a
called function is caught and becomes a result; none escapes.

``read``, ``read_log`` and ``append`` default, at call time, to gitread.run, writer.read_log and writer.append_event
(AC10); tests pass stand-ins.

Purity (AC12): this module starts no process except through ``read``, opens no file itself, reads no clock and no
environment variable, grants and releases no lease, creates no store and builds no event-log line itself.

Limits (AC13):
- The PATH git is found by is the caller's precondition (DEF-0052 G1).
- declared (intent_versions and retries) and values (the contract's declared fields, the policy's rules, the articles,
  the profiles, the delegation and the versions) are caller data, not bound to the hashed contract bytes, as the
  governor's own limit says (decision D-633 C1). One field is bound to the bytes (task TASK-128, DEF-0117 first gap):
  the governor sees owner_kept_act False only when the contract bytes give exactly one line owner_kept_act: false at
  column 0, no other line that begins with owner_kept_act in any case or spacing, after spaces, quote characters and a
  question mark are removed (a duplicate, a case or spacing variant, a quoted or explicit-key spelling, a missing key
  and bytes that are not UTF-8 all count as not false), and none of these characters: a byte-order mark, a carriage
  return or a control character (U+0000 to U+0009, U+000B to U+001F, U+007F, U+0080 to U+009F, U+2028 and U+2029,
  which the contract reader also refuses) and, beyond the reader, U+200B to U+200F and U+2060; a comment line is
  never counted as another line; and the line right after the exact line, if it is not blank, does not start with a
  space (an indented line there continues the value, so the reader reads a string and not false). In every other case
  it sees True, whatever values say: the contract mapping is copied as a plain dict and the copy's owner_kept_act is
  set to True, so what is tested is what derive_inputs reads, the caller's mapping is not changed and no refusal is
  added; a contract that is not a plain dict is passed on as before and derive_inputs refuses it. The
  rule is textual: it reads lines, not YAML, but it mirrors the contract reader's refusals that bear on a column-0 line
  (a line out of the key form, a document marker, a double-quoted value that does not close on its line or holds a
  backslash, a flow value left unclosed, a plain value the reader refuses, an empty value or a sequence item out of
  place, a repeated key), so none of those forms leaves the exact line false. Not mirrored: the refusals on indented
  lines and inside a flow collection, the indentation of folded scalars, and the size and depth limits; bytes that
  the reader refuses there can still leave the exact line false, and no approved contract carries them. The reason: a
  False that the approved contract does not carry never reaches the governor. The bytes read are the ones the caller
  gives, checked first against the approved contract_hash; a run-made contract's approval refusal and the run's path
  refusal remain the first filters. Only owner_kept_act is bound: the other values fields stay caller data (D-633
  C1), and the second gap of DEF-0117, the acts that stay the owner's outside the path rules, stays with the
  approver. This repository's contracts write input_state.intent_versions as path
  to SHA-256, not specification 2's version form, so the caller maps them (decision D-634 E1).
- The mode check (task TASK-192) is a full refusal: it does not decide which folders are open, so a symlink or a gitlink
  anywhere in a task commit refuses the evaluation. A tree is read as its raw bytes (DEF-0166), so no name is
  quoted and a name of any bytes other than NUL and "/" is an entry; a name that is not UTF-8 is decoded with
  surrogateescape and equals no listed path. The type of an entry is taken from its mode, and an id is read as a
  tree only after its own type was read. The check reads trees, not blobs, so it does not look at a file's
  content. The cap of 512 counts the commits that the walk read (they are handed on, not read again) and the trees read;
  a task whose commits and trees together exceed it is refused with "bound". Only the modes 100644 and 100755 count
  as regular (a legacy mode such as 100664 is refused).
- One evaluation of a task runs at a time: the writer reads the log and appends with no check that it is unchanged
  since this module's read.
- The walk has a bound and reads every task commit each time. It ends at the first commit without the task's trailer.
  When the approved contract bytes name an input_state.base_commit, the first-parent commits from the commit that ended
  the walk down to the base are read too, and a merge, a root, the bound, a commit that carries the task's trailer or a
  trailer finding (DEF-0215), or a commit that changes a path that matches the contract's write_set.paths refuses the
  evaluation (reason git, merge or bound; DEF-0212). A commit between that has no trailer or another task's
  exact trailer and changes only other paths is accepted, and its paths do not reach the governor on the CLI path:
  the CI's G0 refuses both outside origin/main and does not judge commits already on origin/main. Contract
  bytes with no base_commit key line are not checked; the command aieos evaluate refuses them at its policy_ref step.
  A base_commit that the line form and the contract reader do not both show, or show differently, refuses; so does a
  write_set.paths that is not a non-empty list of str. The line form reads bytes that are not UTF-8 with each
  undecodable byte replaced; the contract reader decodes them strictly, so such bytes that show a base line are
  refused, and with no base_commit key line the contract is not checked. A task
  rebased onto a later main, with trailer-less commits that change write-set paths, is refused. evaluation_sources._walk
  is not changed by DEF-0212 and ends at the same commit without the check. A merge in the task's commits is refused.
  The commit that ended the walk is read by the same trailer rule by the walk itself, and when the approved
  contract bytes name an input_state.base_commit every first-parent commit from it down to the base (the base not) is
  read by that rule too, so a trailer finding on any of them (an AIEOS-Task line in another case, or outside its
  message's last paragraph), as does a message with no body that names the task, refuses every evaluation of the task
  (fail closed). With no base_commit key line only the commit that ended the walk is read.
- State transitions are not checked: the state is the last state-setting event's, so a log that the writer let
  through out of the state machine's order (for example a decision with next_task_state IN_REVIEW after one with
  REWORK and no new submission) is evaluated on the last submission's commit. By erratum E1 a decision that keeps the
  state sets neither the state nor its event; the retries used still count every REWORK decision, as
  execution.rework_count does (task TASK-368).
- The event id does not cover declared, values or ci_read_in_run: a rerun over the same state-setting event and records
  whose computed record differs (other declared, values or policy, or with levels other answers read) is refused with
  reason "store" by the writer's conflict; only an equal record gives "duplicate".
- Records of the CI channel are the caller's to give (no network). The records of specification 4 section 10 and its
  reconciliation are not made here.
- The tests use stand-ins for the writer, so the real store's path is covered by the writer's tests and not end to
  end.
- A violation.detected of the task anywhere in the log makes every later evaluation of the task REJECT, also after a
  later task.approved and a new submission, as a blocking record.added does (task TASK-053 AC4; decision D-1012 M1),
  where the task is evaluable (VERIFYING or IN_REVIEW; elsewhere the evaluation is refused with reason "state"),
  unless a blocking record left out (task TASK-054), or an in-form 'fail' record left out that differs from the kept
  record (task TASK-055), refuses it with reason "records".
  A session fenced out leaves no violation.detected, only the writer's refusal record, read as before.
- Of task TASK-054 (its AC3 and AC8), the cost of failing closed: a blocking record left out, out of form or for a
  repeated record_id, refuses every evaluation of the task with reason "records" and nothing appended, the rerun
  included and also after a later task.approved and a new submission (the span is the whole log), so such a task is
  neither accepted nor rejected by evaluation and stays in VERIFYING or IN_REVIEW until it is superseded by a new
  task; one given only through extra_records refuses only while it is given. event_id_of and the governor are
  unchanged; records.py's uniqueness rule is unchanged (a repeated record_id is still accepted into the log); a
  repeated record_id between records that are not blocking is left out with a finding as before, except an in-form
  'fail' record that differs from the kept record, which task TASK-055 makes refuse; the limits of task TASK-053 (its
  AC7) stand; no conformance set or fixture is changed.
- Of task TASK-055 (its AC3 and AC8): a record with outcome fail left out for a repeated record_id refuses the
  evaluation unless it equals the kept record as a whole mapping, so a differing 'fail' is never hidden from the
  governor; the cost is TASK-054's: such a task is refused at every
  evaluation, the rerun included and also after a later task.approved and a new submission, and stays in VERIFYING
  or IN_REVIEW until it is superseded by a new task; one given only through extra_records refuses only while it is
  given. The rule over-refuses: a left-out 'fail' whose absence would change no decision (a record about another
  subject (governor.py skips it), a stale record, an authority record, a record that is not an observation or has no
  evidence type or binding) refuses too (fail closed). A left-out 'pass' record is left out with a finding, as its
  absence can only lower the decision, and so is an out-of-form record that is not blocking, which the governor does
  not use. Records are still selected by the event envelope's task_id, not by the
  record's subject. event_id_of, the governor and records.py's uniqueness rule are unchanged; the limits of task
  TASK-054 (its AC8) stand.
- Also of task TASK-053 (its AC7): no task.* event follows STOP: violation, so until an evaluation runs the task stays
  READY with no lease and the next Resume Check may CONTINUE again; no bound on repeated STOP: violation
  (specification 5 section 11 point 12); a fence refusal's record is labelled refused_submission; F-a is kept (replay
  needs a fresh root from its caller); a passing replay with a violation shows the core's handling of a recorded
  violation, never that any hook observes anything (C6 unmeasured); no conformance set or fixture is changed
  (ADV-02's fixture is a later task); no observed read-set call is made; a run against the real writer's files is not
  tested.

The older governor (task TASK-345; DEF-0137): evaluate_task takes the optional keyword gov, a module whose derive_inputs
and evaluate are used in place of the governor's, and, where the values hold levels, its _record_id; every other use of
the governor here is the checked tree's. Only
decision_replay.py passes it, to replay a record of an older governor; with no gov the function is as before.
"""

import datetime
import hashlib
import os
import re

from aieos_bootstrap import derived_channel
from aieos_bootstrap import derived_facts
from aieos_bootstrap import gitread
from aieos_bootstrap import governor
from aieos_bootstrap import records
from aieos_bootstrap import recovery
from aieos_bootstrap import writer

_TASK = re.compile(r'TASK-[0-9]+')
_VERSION = re.compile(r'v[0-9]+')
_PARAGRAPH = re.compile(r'\n[ \t]*\n')
_ZERO = datetime.timedelta(0)
ID_PREFIX = 'evaluation'
EVENT_TYPE = 'decision.acceptance'
EVALUABLE = ('VERIFYING', 'IN_REVIEW')
RECORD_EVENTS = ('record.added', 'violation.detected')  # task TASK-053 AC1
RESULT_KEYS = frozenset({'result', 'reason', 'findings', 'event_id', 'changed_paths', 'decision', 'next_task_state'})
DIFF_FORM = ['diff-tree', '--no-commit-id', '--name-only', '-r', '--no-renames', '--no-ext-diff', '--no-textconv', '-z',
             '--root']
REGULAR_MODES = ('100644', '100755')  # TASK-192: the only modes a changed path may have, on each side where it is present
MAX_OBJECT_READS = 512  # TASK-192: the most distinct objects (commits, trees) of one _changed_paths call; "bound"
_RAW_MODE = re.compile(rb'[0-7]{5,6}')  # DEF-0166: the mode of an entry of a tree's raw bytes


class _Stop(Exception):
    """A refusal found inside a step: its reason and findings."""

    def __init__(self, reason, findings):
        Exception.__init__(self, reason)
        self.reason = reason
        self.findings = list(findings)


def _result(result, reason=None, findings=(), event_id=None, changed_paths=None, decision=None, next_task_state=None):
    return {'result': result, 'reason': reason, 'findings': list(findings), 'event_id': event_id,
            'changed_paths': changed_paths, 'decision': decision, 'next_task_state': next_task_state}


def _is_str(value):
    return isinstance(value, str) and value != ''


def _is_int(value, low, high):
    return isinstance(value, int) and not isinstance(value, bool) and low <= value <= high


def _argument_findings(root, repo, task_id, contract_bytes, declared, values, extra_records, recorder, now, max_commits):
    """AC1: what is wrong with the arguments, as a list of findings (empty when every argument is in form)."""
    found = []
    for name, value in (('root', root), ('repo', repo)):
        if not (_is_str(value) and os.path.isabs(value)):
            found.append('argument: %s is not a non-empty absolute path string' % name)
    if not (isinstance(task_id, str) and _TASK.fullmatch(task_id)):
        found.append('argument: task_id is not TASK- followed by digits')
    if not isinstance(contract_bytes, bytes):
        found.append('argument: contract_bytes is not bytes')
    ok = isinstance(declared, dict) and set(declared) == {'intent_versions', 'retries'}
    iv = declared.get('intent_versions') if ok else None
    if not (ok and isinstance(iv, dict) and all(_is_str(k) and isinstance(v, str) and _VERSION.fullmatch(v)
                                                 for k, v in iv.items())):
        found.append('argument: declared is not {intent_versions: {id: "v" and digits}, retries}')
    elif not _is_int(declared['retries'], 0, 100):
        found.append('argument: declared retries is not an int from 0 to 100')
    if not isinstance(values, dict):
        found.append('argument: values is not a dict')
    if not isinstance(extra_records, list):
        found.append('argument: extra_records is not a list')
    if not _is_str(recorder):
        found.append('argument: recorder is not a non-empty string')
    if not (isinstance(now, datetime.datetime) and now.tzinfo is not None and now.utcoffset() == _ZERO
            and now.microsecond == 0):
        found.append('argument: now is not a timezone-aware datetime in UTC with whole seconds')
    if not _is_int(max_commits, 1, 10000):
        found.append('argument: max_commits is not an int from 1 to 10000')
    return found


def _plan(contract_bytes):
    """(the verification plan of the contract's bytes, a finding or None). The reader of contracts is imported here only,
    never at module load: it imports the Resume Check, whose bytes the decision replay checks before any import."""
    try:
        from aieos_bootstrap import base_inputs
        contract = base_inputs._parse_contract_text(contract_bytes.decode('utf-8'))
        plan = contract['verification_plan']
        if not isinstance(plan, list):
            raise ValueError('verification_plan is not a list')
        return plan, None
    except Exception as exc:
        return [], ('channel: the verification plan cannot be read from the contract (%s); no record bound by a gate '
                    'keeps its class' % type(exc).__name__)


def _lowered(record):
    """The record as the governor reads it when the check lowers it: without ci_run and held_acceptance."""
    return {k: v for k, v in dict(record, source_class='agent_declared').items() if k not in ('ci_run', 'held_acceptance')}


def _channel(events, task_id, contract_bytes, payloads, kept, standing=None, accepted=None):
    """The derived-channel check between the kept records and the governor (specification 2 section 10 point 11; DEF-0051):
    (the records the governor reads, the findings). Records of the log are judged with the log's facts; a record that came
    from extra_records is judged with no event envelope, so it never takes one of the log. A lowered record counts as
    agent_declared, except that a record whose outcome is fail or blocking keeps its stated class and that a ci_fetch or
    held_decision record is not lowered; a record that keeps its class by a held decision gives an advisory finding. A
    dict given as standing receives the check's result per record id, and a set given as accepted the ids of the ci_fetch
    records that the facts accept."""
    plan, finding = _plan(contract_bytes)
    notes = [finding] if finding else []
    built = derived_facts.derived_facts(events, task_id, plan)
    if accepted is not None:
        accepted.update(built['facts']['core_records'])
    notes += ['channel: ' + f for f in built['findings']]
    from_log = {id(p) for p in payloads}
    groups = ([r for r in kept if id(r) in from_log], [r for r in kept if id(r) not in from_log])
    standing = {} if standing is None else standing
    for records_of, facts in zip(groups, (built['facts'], dict(built['facts'], events=[]))):
        if not records_of:
            continue
        answer = derived_channel.check_records(records_of, facts)
        notes += ['channel: %s: %s' % (f['reason'], f['detail']) for f in answer['findings']]
        for result in answer['results']:
            standing[result['record_id']] = result
    judged = []
    for record in kept:
        # a record with no answer of the check is lowered (fail closed)
        result = standing.get(record['record_id'], {'standing': 'agent_declared', 'reasons': ['the check gave no answer']})
        stated = record.get('source_class')
        if (result['standing'] != 'agent_declared' or stated in (None, 'agent_declared')
                or (record.get('evidence_type') == records.CI_FETCH_TYPE and 'ci_fetch' in record)
                or (record.get('evidence_type') == records.HELD_DECISION_TYPE and 'held_decision' in record)):
            # a ci_fetch or held_decision record is evidence of no requirement (no profile names it), so it has nothing
            # to lose; lowering it would only make it fail its own form (D-8558; task TASK-203)
            judged.append(record)
            if (result['standing'] in ('decision_agent', 'same_lineage_review') and 'decision_ref' in record):
                notes.append('channel: record %r keeps its class by a held decision; its standing is advisory'
                             % record['record_id'])
        elif record.get('outcome') in ('fail', 'blocking'):
            judged.append(record)
            notes.append('channel: record %r keeps its class (outcome %s) though the check finds: %s'
                         % (record['record_id'], record.get('outcome'), '; '.join(result['reasons'])))
        else:
            judged.append(_lowered(record))
            notes.append('channel: record %r counts as agent_declared: %s'
                         % (record['record_id'], '; '.join(result['reasons'])))
    return judged, notes


def _task_events(read_log, root, task_id, seen=None):
    """AC2: (contract_hash, state, state-setting event_id, evaluated commit, retries used, the task's record payloads).
    A list given as seen receives the log's events, duplicate lines left out."""
    data = read_log(root)
    if not isinstance(data, bytes):
        raise _Stop('log', ['log: read_log gave %s, not bytes' % type(data).__name__])
    report = records.check_log(data)
    found = ['log: line %d: %s' % (n, f) for n, f in report.findings()]
    if found:
        raise _Stop('log', found)
    events = [line.event for line in report.lines if line.duplicate_of is None]
    if seen is not None:
        seen.extend(events)
    mine = [e for e in events if e.get('task_id') == task_id]
    approved = [i for i, e in enumerate(mine) if e['type'] == 'task.approved']
    if not approved:
        raise _Stop('state', ['state: the log holds no task.approved of %s' % task_id])
    contract_hash = mine[approved[-1]]['payload']['contract_hash']
    state = setter = commit = None
    used = 0
    for e in mine[approved[-1] + 1:]:
        kind = e['type']
        if kind == 'task.submitted':
            state, setter, commit = 'VERIFYING', e['event_id'], e['payload']['commit']
        elif kind == EVENT_TYPE:
            nxt = e['payload'].get('next_task_state')
            if nxt == 'REWORK':
                used += 1  # every such decision counts (specification 1 section 5.1; task TASK-368)
            if isinstance(nxt, str) and nxt != state:  # erratum E1 to AC2 (decision D-636)
                state, setter = nxt, e['event_id']
        elif kind.startswith('task.'):
            raise _Stop('state', ['state: %s after the last task.approved leaves a state this path does not '
                                  'evaluate' % kind])
    if state not in EVALUABLE or commit is None:
        raise _Stop('state', ['state: the task is in %s with %s; only VERIFYING or IN_REVIEW after a submission is '
                              'evaluated' % (state, 'no submission' if commit is None else 'a submission')])
    payloads = [e['payload'] for e in events if e['type'] in RECORD_EVENTS and e.get('task_id') == task_id]
    return contract_hash, state, setter, commit, used, payloads


def _read_failure(name, r):
    """AC4, AC5: why a read result does not count, or None when it does."""
    if not isinstance(r, dict) or not {'exit', 'out', 'err', 'error'} <= set(r):
        return 'git: %s gave no result in gitread.run\'s form' % name
    if r['error'] is not None:
        return 'git: %s was not run or did not finish: %s' % (name, r['error'])
    if r['exit'] != 0:
        return 'git: %s exited with %r' % (name, r['exit'])
    return None


def _belongs(message, task_id):
    """AC4 (decision D-634): True when the commit is the task's, False when the walk ends at it; raises _Stop for a
    trailer finding or this task's AIEOS-Task line in a message with no body."""
    trailer, findings = recovery.trailers(message)
    if findings:
        raise _Stop('git', ['git: a commit\'s trailers give a finding: %s' % '; '.join(findings)])
    paragraphs = [p for p in _PARAGRAPH.split(message.strip('\n')) if p.strip()]
    if trailer['task'] != task_id:
        return False
    if len(paragraphs) < 2:
        raise _Stop('git', ['git: a message with no body names %s; its trailer is not trusted (DEF-0052 F6)' % task_id])
    return True


class _Chain(list):
    """TASK-192: the task's commits as _task_commits gives them; ``raw`` holds the bytes of each commit that the walk read
    (the task's commits and the commit that ended the walk), so that _changed_paths does not read a commit a second
    time. ``ended`` (DEF-0212) is the id of the commit that ended the walk by the trailer rule, the first commit that is
    not the task's, or None when the walk reached a commit with no parent."""

    def __init__(self):
        list.__init__(self)
        self.raw = {}
        self.ended = None


def _task_commits(read, repo, task_id, commit, max_commits):
    """AC4: the task's commits, newest first (a _Chain: a list that also keeps the bytes of every commit the walk read).
    A finding of _belongs raised here names the commit (DEF-0228 (iv))."""
    out = _Chain()
    current = commit
    while current is not None:
        r = read(repo, ['cat-file', '-p', current])
        why = _read_failure('cat-file -p %s' % current, r)
        if why is not None:
            raise _Stop('git', [why])
        out.raw[current] = r['out']
        parsed = gitread.parse_commit(r['out'])
        if parsed['error'] is not None:
            raise _Stop('git', ['git: commit %s is out of form: %s' % (current, parsed['error'])])
        try:
            belongs = _belongs(parsed['message'], task_id)
        except _Stop as stop:
            raise _Stop('git', ['git: commit %s: %s' % (current, f[len('git: '):]) for f in stop.findings])
        if not belongs:
            if not out:
                raise _Stop('git', ['git: the evaluated commit %s is not a commit of %s' % (current, task_id)])
            out.ended = current
            break
        if len(parsed['parents']) > 1:
            raise _Stop('merge', ['merge: commit %s has %d parents; a task has no merge' % (current, len(parsed['parents']))])
        out.append(current)
        if len(out) > max_commits:
            raise _Stop('bound', ['bound: the task has more than %d commits' % max_commits])
        current = parsed['parents'][0] if parsed['parents'] else None
    return out


_BASE_KEY = re.compile(r'\s*[\'"]?base_commit[\'"]?\s*:')
_BASE_LINE = re.compile(r'  base_commit: ([0-9a-f]{40})')


def _contract_base(contract_bytes):
    """DEF-0212: the base commit of the approved contract bytes by the line form. ('absent', None) when no line that
    does not start with "#" has the key form of base_commit (any indentation, either quote or none); ('ok', the 40
    hexadecimal characters) when exactly one such line is exactly "  base_commit: " and 40 lowercase hexadecimal
    characters and the last line before it that starts in column 0 and is not a comment is "input_state:"; else ('bad',
    None). Bytes that are not UTF-8 are read with each undecodable byte replaced: such a contract with no
    base_commit key line is not checked (P1); one that shows a base line is refused, because the contract reader
    refuses the bytes."""
    lines = bytes.decode(contract_bytes, 'utf-8', 'replace').split('\n')
    keyed = [n for n, ln in enumerate(lines) if not ln.startswith('#') and _BASE_KEY.match(ln)]
    if not keyed:
        return 'absent', None
    found = _BASE_LINE.fullmatch(lines[keyed[0]])
    heads = [ln for ln in lines[:keyed[0]] if ln and ln[0] not in ' #']
    if len(keyed) != 1 or found is None or not heads or heads[-1] != 'input_state:':
        return 'bad', None
    return 'ok', found.group(1)


def _walk_anchor(contract_bytes):
    """DEF-0212: (None, None) when the contract is not checked (it has no base_commit key line and the contract reader
    sees none), else (the base commit, the write_set.paths patterns); a refusal with reason git when the base cannot be
    bound. The bytes are read by the line form (_contract_base) and once by the contract reader (base_inputs, imported
    here only, as _plan does); a base that only one of them shows, a base that they show differently, a line out of
    form and a write set that is not a non-empty list of str refuse."""
    state, base = _contract_base(contract_bytes)
    try:
        from aieos_bootstrap import base_inputs
        contract = base_inputs._parse_contract_text(contract_bytes.decode('utf-8'))
    except Exception:
        contract = None
    given = contract.get('input_state') if isinstance(contract, dict) else None
    seen = isinstance(given, dict) and 'base_commit' in given
    if state == 'absent':
        if seen:
            raise _Stop('git', ['git: the contract names a base_commit that the line form does not show; the end of '
                                'the walk cannot be checked'])
        return None, None
    if state == 'bad':
        raise _Stop('git', ['git: the approved contract has a base_commit line out of the exact form; the end of the '
                            'walk cannot be checked'])
    if not seen or given['base_commit'] != base:
        raise _Stop('git', ['git: the contract reader does not show the base_commit that the line form shows; the end '
                            'of the walk cannot be checked'])
    write_set = contract.get('write_set')
    patterns = write_set.get('paths') if isinstance(write_set, dict) else None
    if not (type(patterns) is list and patterns and all(type(p) is str for p in patterns)):
        raise _Stop('git', ['git: the approved contract holds no readable write_set.paths; the end of the walk cannot '
                            'be checked'])
    return base, patterns


def _check_walk_end(read, repo, commits, contract_bytes, max_commits, task_id):
    """DEF-0212 (rule 19 B5a (c)), DEF-0215: when the approved contract bytes name an input_state.base_commit, the
    first-parent line from the commit that ended the walk down to that base must reach it within max_commits (reason
    bound), and no commit on the way, the ended commit included and the base not, may be a merge (reason merge), carry
    the trailer of task_id or give a trailer finding (_belongs), or change a path that matches a write_set.paths pattern
    (governor.matches); a root reached, a read that fails, a trailer and a hit refuse with reason git. The ended commit
    has no trailer of the task by construction; a commit below it that has one is a task commit hidden below a commit
    without the trailer, and its paths would not reach the governor. Limits: contract bytes with no base_commit key
    line are not checked; a commit between that has another task's trailer or none and changes only other paths is
    accepted and its paths do not reach the governor (for a trailer-less one the CI's G0 refuses it outside origin/main
    and does not judge commits already on origin/main); a task rebased onto a later main with such commits that change
    write-set paths, or farther than max_commits from its base, is refused. A finding of _belongs for a commit on this
    walk is raised with a prefix that names the commit and the contract base, in place of the finding's own "git: "."""
    base, patterns = _walk_anchor(contract_bytes)
    if base is None:
        return
    current = commits.ended
    for _ in range(max_commits):
        if current is None:
            raise _Stop('git', ['git: the walk reached a commit with no parent, not the contract base %s' % base])
        if current == base:
            return
        held = commits.raw.get(current)
        if held is None:
            r = read(repo, ['cat-file', '-p', current])
            why = _read_failure('cat-file -p %s' % current, r)
            if why is not None:
                raise _Stop('git', [why])
            held = r['out']
        parsed = gitread.parse_commit(held)
        if parsed['error'] is not None:
            raise _Stop('git', ['git: commit %s is out of form: %s' % (current, parsed['error'])])
        if len(parsed['parents']) > 1:
            raise _Stop('merge', ['merge: commit %s has %d parents; a task has no merge'
                                  % (current, len(parsed['parents']))])
        try:
            belongs = _belongs(parsed['message'], task_id)
        except _Stop as stop:
            where = ('git: commit %s lies on the walk from the commit that ended the task\'s commits to the contract '
                     'base %s: ' % (current, base))
            raise _Stop('git', [where + f[len('git: '):] for f in stop.findings])
        if belongs:
            raise _Stop('git', ['git: commit %s lies below the commit that ended the task\'s commits and carries the '
                                'trailer of %s; its paths cannot reach the governor' % (current, task_id)])
        d = read(repo, DIFF_FORM + [current])
        why = _read_failure('diff-tree %s' % current, d)
        if why is not None:
            raise _Stop('git', [why])
        changed = gitread.parse_paths(d['out'])
        if changed['error'] is not None:
            raise _Stop('git', ['git: the paths of %s are out of form: %s' % (current, changed['error'])])
        hit = [p for p in changed['paths'] if any(governor.matches(w, p) for w in patterns)]
        if hit:
            raise _Stop('git', ['git: commit %s lies between the task\'s commits and the contract base %s without the '
                                'task\'s trailer and changes %r of the write set' % (current, base, hit)])
        current = parsed['parents'][0] if parsed['parents'] else None
    raise _Stop('bound', ['bound: the walk from the commit that ended the task\'s commits did not reach the contract '
                          'base %s within %d commits' % (base, max_commits)])


class _Objects:
    """TASK-192 (DEF-0164): the object reads of one _changed_paths call through the seam ``read``, a commit with "cat-file
    -p" and a tree with "cat-file -t" and then "cat-file tree" (DEF-0166): each object is read once, and no more than
    MAX_OBJECT_READS distinct objects are read (reason "bound"), so a tree costs up to two reads."""

    def __init__(self, read, repo, known=None):
        self.read = read
        self.repo = repo
        self.cache = dict(known or {})
        self.trees_typed = set()

    def room(self, oid):
        if oid not in self.cache and len(self.cache) >= MAX_OBJECT_READS:
            raise _Stop('bound', ['bound: more than %d objects are read to check the file modes of the changed paths'
                                  % MAX_OBJECT_READS])

    def typed(self, oid):
        """DEF-0166: "cat-file tree" follows a commit or tag id to its tree, so an id is read as a tree only after
        "cat-file -t" of it answered "tree"; an id that was already read as a commit is asked too."""
        if oid in self.trees_typed:
            return
        self.room(oid)
        r = self.read(self.repo, ['cat-file', '-t', oid])
        why = _read_failure('cat-file -t %s (tree)' % oid, r)
        if why is not None:
            raise _Stop('git', [why])
        if r['out'] != b'tree\n':
            raise _Stop('git', ['git: object %s is read as a tree but its type is %s' % (oid, repr(r['out'])[:40])])
        self.trees_typed.add(oid)

    def get(self, oid, what, form='-p'):
        if oid in self.cache:
            return self.cache[oid]
        self.room(oid)
        r = self.read(self.repo, ['cat-file', form, oid])
        why = _read_failure('cat-file %s %s (%s)' % (form, oid, what), r)
        if why is not None:
            raise _Stop('git', [why])
        self.cache[oid] = r['out']
        return r['out']

    def commit(self, oid):
        parsed = gitread.parse_commit(self.get(oid, 'commit'))
        if parsed['error'] is not None:
            raise _Stop('git', ['git: commit %s is out of form: %s' % (oid, parsed['error'])])
        return parsed

    def tree(self, oid):
        """The entries {name: (mode, type, id)} of a tree's raw bytes (DEF-0166): "<mode> <name>" NUL and the object's id
        in binary (half as many bytes as the tree's own hexadecimal id has characters). The mode "40000" is read as
        "040000" (a mode is 5 or 6 octal digits); the type is tree for it, commit for "160000" and
        blob for every other mode; a name is decoded as UTF-8 with surrogateescape. An entry
        out of form (no space, no NUL, a short id, a mode that is not octal digits, an empty
        name, a "/" in a name) and a name listed twice stop, as does an id that is not a tree."""
        self.typed(oid)
        data = self.get(oid, 'tree', 'tree')
        width = len(oid) // 2
        entries = {}
        pos = 0
        while pos < len(data):
            space = data.find(b' ', pos)
            nul = data.find(b'\0', space + 1) if space >= 0 else -1
            end = nul + 1 + width
            if space < 0 or nul < 0 or end > len(data) or _RAW_MODE.fullmatch(data[pos:space]) is None:
                raise _Stop('git', ['git: an entry of tree %s is out of form' % oid])
            raw = data[space + 1:nul]
            if raw == b'' or b'/' in raw:
                raise _Stop('git', ['git: an entry of tree %s is out of form' % oid])
            name = raw.decode('utf-8', 'surrogateescape')
            if name in entries:
                raise _Stop('git', ['git: tree %s names an entry twice' % oid])
            mode = data[pos:space].decode('ascii').rjust(6, '0')
            kind = 'tree' if mode == '040000' else 'commit' if mode == '160000' else 'blob'
            entries[name] = (mode, kind, data[nul + 1:end].hex())
            pos = end
        return entries


def _mode_at(objects, tree_id, path):
    """The mode text of the entry that a path names in a tree; None when the path is absent (or there is no tree); a
    component that is not a tree where the path goes deeper gives "not-a-tree:" and its mode."""
    if tree_id is None:
        return None
    current = tree_id
    parts = path.split('/')
    for number, part in enumerate(parts):
        entry = objects.tree(current).get(part)
        if entry is None:
            return None
        mode, kind, oid = entry
        if number == len(parts) - 1:
            return mode
        if kind != 'tree':
            return 'not-a-tree:' + mode
        current = oid
    return None


def _check_modes(objects, commit, path, new_tree, old_tree):
    """TASK-192: every changed path must be a regular file (mode 100644 or 100755) on each side where it is present, and be
    present on at least one side; anything else refuses (reason "git"), so no symlink, no gitlink and no folder is ever
    listed as a changed path that the governor then trusts."""
    sides = (('new', _mode_at(objects, new_tree, path)), ('old', _mode_at(objects, old_tree, path)))
    present = [(side, mode) for side, mode in sides if mode is not None]
    if not present:
        raise _Stop('git', ['git: the path %r of commit %s is found on neither side of its change' % (path, commit)])
    for side, mode in present:
        if mode not in REGULAR_MODES:
            raise _Stop('git', ['git: the path %r of commit %s is not a regular file on the %s side (mode %s)'
                                % (path, commit, side, mode)])


def _changed_paths(read, repo, commits):
    """AC5: the union of the task's commits' paths, sorted; and (TASK-192) each path's mode checked on both sides."""
    paths = set()
    objects = _Objects(read, repo, getattr(commits, 'raw', None))
    for c in commits:
        r = read(repo, DIFF_FORM + [c])
        why = _read_failure('diff-tree %s' % c, r)
        if why is not None:
            raise _Stop('git', [why])
        parsed = gitread.parse_paths(r['out'])
        if parsed['error'] is not None:
            raise _Stop('git', ['git: the paths of %s are out of form: %s' % (c, parsed['error'])])
        commit = objects.commit(c)
        if len(commit['parents']) > 1:
            raise _Stop('merge', ['merge: commit %s has %d parents; a task has no merge' % (c, len(commit['parents']))])
        old_tree = objects.commit(commit['parents'][0])['tree'] if commit['parents'] else None
        for path in parsed['paths']:
            _check_modes(objects, c, path, commit['tree'], old_tree)
        paths.update(parsed['paths'])
    if not paths:
        raise _Stop('git', ['git: the task\'s commits change no path'])
    return sorted(paths)


def _kept(payloads, extra_records):
    """AC7: the records the governor reads, a finding for each one left out, and (task TASK-054 AC1) a finding for
    each left-out record whose outcome is 'blocking', unless its record_id equals that of an earlier kept blocking
    record with the same blocking_kind and subject (erratum E1 to AC1); and (task TASK-055 AC1) a finding for each
    in-form record whose outcome is 'fail' left out for a record_id an earlier kept record has, unless it equals that
    kept record as a whole mapping."""
    kept, found, hidden, seen, kinds, by_id = [], [], [], set(), {}, {}
    for n, (where, rec) in enumerate([('log', p) for p in payloads] + [('extra_records', r) for r in extra_records], 1):
        problems = records.check_record(rec)
        rid = rec.get('record_id') if isinstance(rec, dict) else None
        if problems:
            found.append('records: a record from %s is left out: %s' % (where, '; '.join(str(f) for f in problems)))
        elif not isinstance(rid, str) or rid in seen:
            found.append('records: a record from %s is left out: its record_id %r is repeated' % (where, rid))
            if isinstance(rid, str) and rid in by_id and rec.get('outcome') == 'fail' and rec != by_id[rid]:
                hidden.append('records: a record with outcome fail from %s, record_id %r, is left out for a repeated '
                              'record_id; the evaluation is refused so that it is not hidden from the governor'
                              % (where, rid))
        else:
            seen.add(rid)
            by_id[rid] = rec
            kept.append(rec)
            if rec.get('outcome') == 'blocking':
                kinds[rid] = (rec.get('subject'), rec.get('blocking_kind'))
            continue
        if not (isinstance(rec, dict) and rec.get('outcome') == 'blocking'):
            continue
        if isinstance(rid, str) and rid in kinds and kinds[rid] == (rec.get('subject'), rec.get('blocking_kind')):
            continue
        name = 'record_id %r' % rid if isinstance(rid, str) else 'the record at position %d' % n
        hidden.append('records: a blocking record from %s, %s, is left out; the evaluation is refused so that it '
                      'is not hidden from the governor' % (where, name))
    return kept, found, hidden


def _ci_verified(events, task_id, contract_bytes, commit, payloads, kept, ids):
    """True only when every id of ids names a kept "read" ci_fetch record of the task in the log whose id is the digest
    of its value (as the facts accept it), at least one kept
    record of the external CI class has the task as subject and the evaluated commit as commit, none of those is
    blocking, and each keeps its class against the facts of those answers only (specification 7 section 3; task
    TASK-366)."""
    wanted = set(ids)
    logged = {id(p) for p in payloads}
    held = {r['record_id'] for r in kept if id(r) in logged and 'ci_fetch' in r and r.get('subject') == task_id
            and r['ci_fetch'].get('result') == 'read'}
    target = [r for r in kept if r.get('source_class') == records.CI_RUN_SOURCE and r.get('subject') == task_id
              and r.get('commit') == commit]
    if not wanted <= held or not target or any(r.get('outcome') == 'blocking' for r in target):
        return False
    strict = [e for e in events if not (e.get('type') == 'record.added' and 'ci_fetch' in e['payload']
                                        and e['payload'].get('record_id') not in wanted)]
    standing, accepted = {}, set()
    _channel(strict, task_id, contract_bytes, payloads, kept, standing, accepted)
    return wanted <= accepted and all(standing.get(r['record_id'], {}).get('standing') == records.CI_RUN_SOURCE
                                      for r in target)


def event_id_of(task_id, setter, record_ids):
    """AC8 (decision D-633 (f)): the SHA-256 hex digest of "evaluation", the task id, the state-setting event's
    event_id and the kept record ids, sorted, joined by LF."""
    return hashlib.sha256('\n'.join([ID_PREFIX, task_id, setter] + sorted(record_ids)).encode('utf-8')).hexdigest()


# TASK-128 (the review findings of D-5559): the characters that make the contract text not false: a byte-order mark, a
# carriage return and the control characters (which the contract reader also refuses, as it does U+2028 and
# U+2029), and, beyond the reader, the zero-width and direction marks U+200B to U+200F and U+2060.
_NOT_FALSE_CHARS = re.compile('[\r\x00-\x09\x0b-\x1f\x7f\x80-\x9f' + chr(0xfeff) + chr(0x2028) + chr(0x2029) + chr(0x200b)
                              + '-' + chr(0x200f) + chr(0x2060) + ']')
# A line that holds the key under another spelling: after spaces, quote characters and a question mark, any case. A
# line that begins with a number sign never matches, so a comment is not another line.
_KEY_LINE = re.compile('[\\s"\'?]*owner_kept_act', re.IGNORECASE)


# TASK-128 (the review findings of D-5578): the contract reader's own forms for a column-0 line, copied as text so that
# this module does not import the contract reader: a key line, the characters that start no plain scalar, and the
# bracket and quote count of a flow value.
_KEY0 = re.compile('([A-Za-z0-9_][A-Za-z0-9_./\\-]*):(?: (.*))?')
_LEADING0 = '@`%?|>!&*\',[]{}#'


def _closed0(text):
    """True when every bracket and quote opened in text is closed."""
    depth, quoted = 0, False
    for ch in text:
        if quoted:
            if ch == '"':
                quoted = False
        elif ch == '"':
            quoted = True
        elif ch in '[{':
            depth += 1
        elif ch in ']}':
            depth -= 1
    return depth <= 0 and not quoted


def _value_in_form(rest, lines, i):
    """(ok, next line index) for a non-empty value text rest that starts on a column-0 line; lines[i:] follow it. It
    mirrors the contract reader: a folded marker is fine; a double-quoted value must close on its line, without a
    backslash and with nothing after it; a flow value must close, its continuation lines being indented and not blank;
    a plain value must not start with an indicator character, be a dash or start with a dash and a space, hold a space
    and a number sign or a colon and a space, or end with a colon."""
    if rest == '>-':
        j = i
        while j < len(lines) and lines[j].strip() == '':
            j += 1
        return j < len(lines) and lines[j].startswith(' '), i
    if rest[0] == '"':
        end = rest.find('"', 1)
        return end >= 0 and '\\' not in rest[1:end] and not rest[end + 1:].strip(' '), i
    if rest[0] in '[{':
        text = rest
        while not _closed0(text):
            if i >= len(lines) or lines[i].strip() == '' or not lines[i].startswith(' '):
                return False, i
            text += ' ' + lines[i].strip(' ')
            i += 1
        return True, i
    bad = (rest[0] in _LEADING0 or rest == '-' or rest.startswith('- ') or ' #' in rest or ': ' in rest
           or rest.endswith(':'))
    return not bad, i


def _top_level_in_form(lines):
    """TASK-128: false when a column-0 line has a form the contract reader refuses: a first content line that is not at
    column 0 or is a sequence item; a document marker; a line that is not a key line or a sequence item; a repeated key;
    a key with an empty value not followed by a line indented by 2 or a column-0 sequence item; a sequence item that is
    not directly after such a key or another item, or that is empty; a value out of form (_value_in_form). Indented
    lines are skipped: they belong to a block."""
    lines = list(lines)
    if lines and lines[-1] == '':
        lines.pop()
    first, seen, pending, seq_ok, i = True, set(), False, False, 0
    while i < len(lines):
        ln = lines[i]
        i += 1
        if ln.strip() == '' or ln.strip().startswith('#'):
            continue
        if ln.startswith(' '):
            if first or (pending and len(ln) - len(ln.lstrip(' ')) != 2):
                return False
            if pending:
                seq_ok = False
            pending = False
            continue
        content = ln.rstrip(' ')
        if content in ('---', '...'):
            return False
        if content == '-' or content.startswith('- '):
            if first or not (pending or seq_ok):
                return False
            item = content[2:].strip(' ')
            if item == '':
                return False
            km = _KEY0.fullmatch(item)
            if km is not None:
                rest = (km.group(2) or '').strip(' ')
                if rest == '':
                    j = i
                    while j < len(lines) and (lines[j].strip() == '' or lines[j].strip().startswith('#')):
                        j += 1
                    ok = j < len(lines) and lines[j].startswith(' ')
                else:
                    ok, i = _value_in_form(rest, lines, i)
            else:
                ok, i = _value_in_form(item, lines, i)
            if not ok:
                return False
            pending, seq_ok = False, True
            continue
        m = _KEY0.fullmatch(content)
        if m is None or pending or m.group(1) in seen:
            return False
        seen.add(m.group(1))
        first, seq_ok = False, False
        rest = (m.group(2) or '').strip(' ')
        if rest == '':
            pending, seq_ok = True, True
            continue
        ok, i = _value_in_form(rest, lines, i)
        if not ok:
            return False
    return not pending


def _says_false(contract_bytes):
    """TASK-128: true only when the contract text holds exactly one line equal to owner_kept_act: false at column 0, no
    other line that holds the key (any case, any spacing, a quote or a question mark before it; a comment line does not)
    and none of the characters of _NOT_FALSE_CHARS, and every column-0 line in the contract reader's form
    (_top_level_in_form), and the line right after the exact line is absent, blank or not indented (an indented line
    there continues the value, which the reader reads as a string); bytes that are not UTF-8 are not false. The rule is
    textual: it reads lines, not YAML, but it mirrors the contract reader's refusals that bear on a column-0 line."""
    try:
        text = bytes.decode(contract_bytes, 'utf-8')
    except UnicodeDecodeError:
        return False
    if _NOT_FALSE_CHARS.search(text) or not _top_level_in_form(text.split('\n')):
        return False
    lines = text.split('\n')
    exact = [ln for ln in lines if ln == 'owner_kept_act: false']
    other = [ln for ln in lines if ln != 'owner_kept_act: false' and _KEY_LINE.match(ln)]
    if len(exact) != 1 or other:
        return False
    after = lines[lines.index('owner_kept_act: false') + 1:][:1]
    return not after or after[0].strip(' ') == '' or not after[0].startswith(' ')


def _bind_owner_kept(vals, contract_bytes):
    """TASK-128: vals itself when its contract is not a plain dict (derive_inputs then refuses it as before), else a copy
    of vals whose contract is a plain dict copy of the caller's, with owner_kept_act True when that copy holds the key
    and the approved bytes do not say false; so what is tested is what derive_inputs reads, and no mapping of the
    caller's is changed."""
    c = vals.get('contract')
    if not isinstance(c, dict):
        return vals
    plain = dict(c)
    if 'owner_kept_act' in plain and not _says_false(contract_bytes):
        plain['owner_kept_act'] = True
    return dict(vals, contract=plain)


def _check_state_paths(paths):
    """TASK-348: a task's change holds no path under the project-state directory (its first segment, without dots and
    spaces at its end, in any letter case), whatever the contract's write set says (specification 7 section 7, the
    state-file rule; DEF-0105 link 1)."""
    state = writer.STATE_DIR.lower()
    bad = [p for p in paths if p.split('/')[0].rstrip('. ').lower() == state]
    if bad:
        raise _Stop('git', ['git: the task changes a path under the project-state directory: %r' % p[:80]
                            for p in bad[:20]])


def evaluate_task(root, repo, task_id, contract_bytes, declared, values, extra_records, recorder, now,
                  max_commits=1000, read=None, read_log=None, append=None, gov=None, ci_read_in_run=None):
    """Evaluate one task (TASK-027 AC1 to AC11); returns a mapping with RESULT_KEYS. gov (task TASK-345; DEF-0137), when
    given, is a module whose derive_inputs and evaluate, and with levels _record_id, are used in place of the governor's;
    only decision_replay.py passes it, to replay a record of an older governor. ci_read_in_run (task TASK-366) is the list of the record ids of the CI
    answers read in this run: evaluate_command.py passes the ones it read and decision_replay.py the ones the decision
    names. Where the values hold levels, None counts as the empty list, the decision always holds the key and its
    record_id covers it; without levels only the form of the argument is checked."""
    gov = governor if gov is None else gov
    read = gitread.run if read is None else read
    read_log = writer.read_log if read_log is None else read_log
    append = writer.append_event if append is None else append

    try:
        found = _argument_findings(root, repo, task_id, contract_bytes, declared, values, extra_records, recorder,
                                   now, max_commits)
    except Exception as exc:  # AC11: an argument whose own methods raise
        found = ['argument: checking the arguments raised %s' % type(exc).__name__]
    if ci_read_in_run is not None and not (type(ci_read_in_run) is list
                                           and all(type(i) is str and i for i in ci_read_in_run)):
        found = list(found) + ['argument: ci_read_in_run is not a list of non-empty str']
    if found:
        return _result('refused', 'argument', found)

    event_id = paths = None
    step = 'log'
    left_out = []
    try:
        events = []
        contract_hash, state, setter, commit, used, payloads = _task_events(read_log, root, task_id, events)
        step = 'contract'
        if hashlib.sha256(contract_bytes).hexdigest() != contract_hash:
            raise _Stop('contract', ['contract: the bytes given do not hash to the approved contract_hash'])
        content_hash = hashlib.sha256(contract_bytes + b'\n' + commit.encode('ascii')).hexdigest()
        step = 'git'
        commits = _task_commits(read, repo, task_id, commit, max_commits)
        _check_walk_end(read, repo, commits, contract_bytes, max_commits, task_id)
        paths = _changed_paths(read, repo, commits)
        _check_state_paths(paths)
        step = 'values'
        given = values.get('changed_paths')
        if not (type(given) is list and given == paths):
            raise _Stop('values', ['values: changed_paths differ from the task\'s change: computed %r, given %r'
                                   % (paths, given)])
        try:
            bound = _bind_owner_kept(dict(values, changed_paths=list(paths)), contract_bytes)
            status = bound.get('status')
            if 'levels' in bound and type(status) is dict and 'CI_CLASS_VERIFIED' in status:  # TASK-366
                bound = dict(bound, status={k: v for k, v in status.items() if k != 'CI_CLASS_VERIFIED'})
            inputs = gov.derive_inputs(bound)
        except Exception as exc:  # AC6
            raise _Stop('values', ['values: derive_inputs raised %s: %s' % (type(exc).__name__, exc)])
        request = {'task_id': task_id, 'task_content_hash': content_hash, 'evaluated_commit': commit,
                   'intent_versions': dict(declared['intent_versions']), 'task_state': state,
                   'changed_paths': list(paths), 'retry_count': {'used': used, 'limit': declared['retries']}}
        step = 'governor'
        kept, left_out, hidden = _kept(payloads, extra_records)
        if hidden:  # task TASK-054 AC1: nothing is appended and the governor is not called
            raise _Stop('records', left_out + hidden)
        judged, notes = _channel(events, task_id, contract_bytes, payloads, kept)
        left_out = left_out + notes
        ids = sorted(set(ci_read_in_run or ())) if 'levels' in bound else None
        if ids is not None and _ci_verified(events, task_id, contract_bytes, commit, payloads, kept, ids):
            # only an exact dict, as the first derivation reads it: the two differ by CI_CLASS_VERIFIED alone
            status = dict(status if type(status) is dict else {}, CI_CLASS_VERIFIED='PASS')
            inputs = gov.derive_inputs(dict(bound, status=status))
        try:
            record = gov.evaluate(request, inputs, judged)
        except Exception as exc:  # AC7
            raise _Stop('governor', left_out + ['governor: evaluate raised %s' % type(exc).__name__])
        if ids is not None:
            record = dict(record, ci_read_in_run=ids)
            record['record_id'] = gov._record_id(record)  # the id covers the key, by the same governor's form
        event_id = event_id_of(task_id, setter, [r['record_id'] for r in kept])
        decision = record.get('decision')
        nxt = record.get('next_task_state')
    except _Stop as stop:
        return _result('refused', stop.reason, stop.findings, event_id, paths)
    except Exception as exc:  # AC11: no exception escapes
        return _result('refused', step, left_out + ['%s: a step raised %s' % (step, type(exc).__name__)], event_id,
                       paths)

    try:
        w = append(root, EVENT_TYPE, record, event_id, now, recorder, task_id=task_id)
        outcome = getattr(w, 'result', None)
        if type(outcome) is not str:
            raise TypeError('the result is not a string')
    except Exception as exc:  # AC8, AC11
        return _result('refused', 'store', left_out + ['store: the append raised or gave no result (%s); whether the '
                                                       'decision was appended is not known' % type(exc).__name__],
                       event_id, paths, decision, nxt)
    if outcome == 'appended':
        return _result('evaluated', None, left_out, event_id, paths, decision, nxt)
    if outcome == 'duplicate':
        return _result('duplicate', None, left_out, event_id, paths, decision, nxt)
    try:
        extra = [f for f in (getattr(w, 'findings', ()) or ()) if type(f) is str]
    except Exception:  # AC11
        extra = []
    return _result('refused', 'store', left_out + ['store: the writer gave %r' % outcome] + extra, event_id, paths,
                   decision, nxt)
