"""The core violation path tied by the live lease (task TASK-070; specification 5 revision 4, section 8 and section 11
point 7, bullets 3 to 6; specification 1 revision 2, section 5.3; specification 3 revision 4, section 8). TASK-070
supersedes TASK-069, which put this call in adapter.py: two accepted tests pin adapter.py's code, so adapter.py is not
changed and the call lives here. TASK-071 hardens it (the points DEF-0084 carries from TASK-070).

One call, a function with no state kept between calls:
``session_violation(root, session_id, observation, event_id, recorder, now, lookup=None, append=None, release=None)``
is the violation path tied to a session by its session id and the one live lease the core's store holds for it
(specification 5 :109, with :108 for what the launcher passes in the environment: the session id and the root, no
token). The token is read core-side from that lease and never returned. The steps, in order, the first that ends giving
the result, a mapping with exactly adapter.RESULT_KEYS:

(1) root and session_id are non-empty strings and now is a timezone-aware datetime in UTC with whole seconds, else
reason "argument"; then event_id must be of exact type str, else "argument: event_id is not a string", before the
lookup is called and before anything is written.
(2) The lookup, lookup(root, session_id, now), by default writer.session_lease reached at call time: a refusal gives
reason "lease" with the lookup's reasons kept as findings[0]'s prefix ("argument", "root", "no_store", "link",
"unreadable", "tables", "session", "ended", "leases" and the others), and every answer other than a tied lease of the
checked shape gives "lease"; "lease_row_without_session" and a "no_lease_row" done cannot arise with a session id
required. The whole reading of the answer runs inside one try: an exception there, refused findings that are not
exactly a list or a tuple, or a refused reason that is not exactly a str collapse to "lease: the lookup gave no tied
lease"; the refused findings keep only their items of exact type str (dropped items never collapse), and with none
left the fixed "lease: the lookup refused (<reason>)" is given. The answer is read directly after an isinstance test,
not through adapter._store_done (both fail closed).
(3) The record, through adapter.violation (reached at call time on the adapter module) with the lease's task_id and
fencing_token, one now for the lookup and the record; append and release are passed through to it, and it defaults
them to the writer's; the observation's subject must be the tied lease's task, else "argument" and nothing is appended.
A production caller passes no lookup, append or release. An exception raised by adapter.violation itself ends as the
plain "entry: <type name>" (the real one catches its own).
(3b) The token removed: the result can carry a fencing token by two routes, the released lease (released and
core['released']) and a release refusal that names the held and the given epoch and counter when another holder has
the task; so released and core['released'] are copied without fencing_token, and every finding of the writer's
token-refusal form, or holding both "epoch" and "counter", is replaced by "release: the lease is held with another
token (not shown)"; the token filter's breadth: any str holding both "epoch" and "counter" is hidden, an unrelated
finding of that shape too. The answer's and core's fields are checked by exact types and fixed values: every finding of
the answer and of core of exact type str, the answer's result and core's result exactly "done" or "refused", the
answer's decision None or exactly "STOP: violation", the reasons a str or None, core's appended and duplicate items of
exact type str, and core, when given, a dict whose keys are exactly violation's result keys (a core with another key
set is refused rather than cut down: a deliberate fail-closed departure from copying only those keys); each field of
the answer and of core is read once, into a plain copy that the checks and the result use (task TASK-186); and so is a
released, where a released that is not exactly a lease (the keys task_id, fencing_token and expires_at, a task id str
and a UTC datetime in whole seconds; the token is dropped, not checked) is refused too; anything else
gives "entry: adapter.violation gave no result mapping", an ending that can follow a record already written. A "done"
may carry released None (a release refused for "token"). The result is a new mapping, the given one never mutated; a
raise there gives "entry: after the record", although the violation, the decision and the release may already be in
the log and the store.
(4) No exception escapes (reason "entry").

A "lease" refusal is no section 8 violation and no STOP: with no live tied lease there is no session to stop and
nothing is appended.

Stated limits: the race between the lookup and the appends (the store and the event log are not one transaction; a
lease lost or granted again between them gives the writer's fence refusal, fail closed); the partial outcome
(violation.detected appended and the decision refused, so the log holds a violation with no STOP: violation; a retry
with the same event_id while the lease is still held completes it, and a different event_id would repeat the
observation's record_id); a repeat after "done" gives "lease"; the session tie and now are the caller's (an early now
makes an expired lease read as live, the fail-open direction); the observed read-set record is left for section 11
point 10. The lookup's lock cost: a lookup refused "unreadable" during a long commit gives "lease", no record, no STOP.
The limit of (3b)'s end: the answer's reason and decision and core's reason are type-checked but not passed through the
token filter, and the lease's task_id, the token's epoch, recorder, root and session_id stay isinstance-checked. It
never writes an observed read-set record, a reads row or a session row, and never opens the store or the event log
itself; it opens no file, starts no process, reads no clock, no environment and no standard input. Its one hook-side
caller is claude_code_pretool_hook (TASK-072), H2b's PreToolUse program.
"""

from aieos_bootstrap import adapter
from aieos_bootstrap import writer

_LEASE_KEYS = frozenset({'task_id', 'fencing_token', 'expires_at'})
_HIDDEN = 'release: the lease is held with another token (not shown)'
_NO_TIED_LEASE = 'lease: the lookup gave no tied lease'
_NO_RESULT_MAPPING = 'entry: adapter.violation gave no result mapping'
_EVENT_ID = 'argument: event_id is not a string'
_CORE_KEYS = frozenset({'result', 'reason', 'findings', 'appended', 'duplicate', 'released'})
_RESULTS = ('done', 'refused')
_DECISION = 'STOP: violation'


def _session_findings(root, session_id, now):
    found = []
    if not adapter._text(root):
        found.append('argument: root is not a non-empty string')
    if not adapter._text(session_id):
        found.append('argument: session_id is not a non-empty string')
    if not adapter._utc_whole(now):
        found.append('argument: now is not a timezone-aware datetime in UTC with whole seconds')
    return found


def _tied(answer):
    """The lease of a lookup answer that is a tied lease of the checked shape (TASK-070 AC2), else None."""
    if not isinstance(answer, writer.StoreResult) or answer.result != 'done' or answer.reason != 'tied':
        return None
    lease = answer.value
    if type(lease) is not dict or set(lease) != _LEASE_KEYS:
        return None
    if not adapter._task(lease['task_id']) or not adapter._token_form(lease['fencing_token']):
        return None
    return lease


def _hides_token(found):
    """Whether a finding holds a token: the writer's token-refusal form or both "epoch" and "counter" (TASK-070 AC1)."""
    return isinstance(found, str) and ((found.startswith('the lease on ') and ' is held with epoch ' in found)
                                       or ('epoch' in found and 'counter' in found))


def _filtered(found):
    return [_HIDDEN if _hides_token(f) else f for f in found]


def _once(mapping):
    """A plain dict of a mapping's items, each read once (TASK-186 AC4)."""
    return {k: mapping[k] for k in mapping}


def _released_ok(lease):
    """Whether a plain released is None or exactly a lease, its token not checked (TASK-186 AC5)."""
    return lease is None or (set(lease) == _LEASE_KEYS and type(lease['task_id']) is str
                             and adapter._task(lease['task_id']) and adapter._utc_whole(lease['expires_at']))


def _without_token(lease):
    return None if lease is None else {k: v for k, v in lease.items() if k != 'fencing_token'}


def _all_str(items):
    return all(type(f) is str for f in items)


def _str_or_none(value):
    return value is None or type(value) is str


def _fixed(value, allowed):
    return type(value) is str and value in allowed


def _lookup_refusal(answer):
    """The "lease" result of a lookup answer with no tied lease (TASK-071 (c)); raises are the caller's to collapse."""
    if isinstance(answer, writer.StoreResult) and answer.result == 'refused':
        if type(answer.reason) is not str or type(answer.findings) not in (list, tuple):
            return adapter._result('refused', 'lease', [_NO_TIED_LEASE])
        found = [f for f in answer.findings if type(f) is str]
        return adapter._result('refused', 'lease', _filtered(found or ['lease: the lookup refused (%s)' % answer.reason]))
    return adapter._result('refused', 'lease', [_NO_TIED_LEASE])


def _token_free(answer):
    """adapter.violation's answer checked and copied with no fencing token in it (TASK-070 AC1, AC3; TASK-071 (a),
    (b)): a new mapping, never the given one and never mutated; _NO_RESULT_MAPPING when the answer is not of the checked
    shape."""
    if not isinstance(answer, dict):
        return adapter._result('refused', 'entry', [_NO_RESULT_MAPPING])
    answer = _once(answer)
    if set(answer) != set(adapter.RESULT_KEYS):
        return adapter._result('refused', 'entry', [_NO_RESULT_MAPPING])
    core = answer['core']
    if not (core is None or isinstance(core, dict)) or not isinstance(answer['findings'], list):
        return adapter._result('refused', 'entry', [_NO_RESULT_MAPPING])
    if not (answer['released'] is None or isinstance(answer['released'], dict)):
        return adapter._result('refused', 'entry', [_NO_RESULT_MAPPING])
    findings = list(answer['findings'])
    released = None if answer['released'] is None else _once(answer['released'])
    if not (_all_str(findings) and _fixed(answer['result'], _RESULTS) and _str_or_none(answer['reason'])
            and (answer['decision'] is None or _fixed(answer['decision'], (_DECISION,))) and _released_ok(released)):
        return adapter._result('refused', 'entry', [_NO_RESULT_MAPPING])
    copied = None
    if core is not None:
        core = _once(core)
        if set(core) != _CORE_KEYS:
            return adapter._result('refused', 'entry', [_NO_RESULT_MAPPING])
        if not all(isinstance(core[k], list) for k in ('appended', 'duplicate', 'findings')):
            return adapter._result('refused', 'entry', [_NO_RESULT_MAPPING])
        if not (core['released'] is None or isinstance(core['released'], dict)):
            return adapter._result('refused', 'entry', [_NO_RESULT_MAPPING])
        copied = dict(core)
        for k in ('appended', 'duplicate', 'findings'):
            copied[k] = list(core[k])
        copied['released'] = None if core['released'] is None else _once(core['released'])
        if not (_all_str(copied['findings']) and _all_str(copied['appended']) and _all_str(copied['duplicate'])
                and _fixed(copied['result'], _RESULTS) and _str_or_none(copied['reason'])
                and _released_ok(copied['released'])):
            return adapter._result('refused', 'entry', [_NO_RESULT_MAPPING])
        copied['findings'] = _filtered(copied['findings'])
        copied['released'] = _without_token(copied['released'])
    return adapter._result(answer['result'], answer['reason'], _filtered(findings), copied, answer['decision'],
                           released=_without_token(released))


def _session_violation(root, session_id, observation, event_id, recorder, now, lookup, append, release):
    try:
        found = _session_findings(root, session_id, now)
        if not found and type(event_id) is not str:  # TASK-071 (0)
            found = [_EVENT_ID]
    except Exception as exc:  # TASK-070 AC1: an argument whose own methods raise
        found = ['argument: checking the arguments raised %s' % type(exc).__name__]
    if found:
        return adapter._result('refused', 'argument', found)
    lookup = writer.session_lease if lookup is None else lookup
    try:
        answer = lookup(root, session_id, now)
    except Exception as exc:  # TASK-070 AC2
        return adapter._result('refused', 'lease', ['lease: session_lease raised %s' % type(exc).__name__])
    try:  # TASK-071 (c): the whole reading of the answer
        lease = _tied(answer)
        if lease is None:
            return _lookup_refusal(answer)
        task_id, token = lease['task_id'], lease['fencing_token']
    except Exception:
        return adapter._result('refused', 'lease', [_NO_TIED_LEASE])
    answer = adapter.violation(root, task_id, token, observation, event_id, recorder, now,
                               append=append, release=release)
    try:
        return _token_free(answer)
    except Exception as exc:  # TASK-070 AC1: the record may already be in the log and the store
        return adapter._result('refused', 'entry', ['entry: after the record: %s' % type(exc).__name__])


def session_violation(root, session_id, observation, event_id, recorder, now, lookup=None, append=None,
                      release=None):
    """Record a violation for the session tied by its session id to the one live lease of the store (TASK-070 AC1 to
    AC4): the lease's task and token are taken core-side and passed to adapter.violation; returns a mapping with
    adapter.RESULT_KEYS that holds no fencing token. No exception escapes."""
    try:
        return _session_violation(root, session_id, observation, event_id, recorder, now, lookup, append, release)
    except Exception as exc:  # TASK-070 AC1: a last guard
        return adapter._result('refused', 'entry', ['entry: %s' % type(exc).__name__])
