"""The composing step of the stale-evidence trigger (task TASK-285; DEF-0030 and DEF-0058): one function that gives
reconcile.reconcile the values of reconcile_values.values_at, on one log and one trigger commit.

``run_trigger(root, repo, trigger_commit, recorder, now, read=None, read_log=None, append=None, max_tasks=1000,
max_commits=1000, rule_results=(), drift_only=False)`` returns a mapping with exactly the keys result ("reconciled" or "refused"), step (None, or the
step that refused: "argument", "log", "values", "articles", "bound" or "reconcile"), findings (a list of strs),
values_uncovered (a list: what values_at could not give), reconcile (reconcile's own mapping, or None) and values
(the values given to reconcile on "reconciled", else None; task TASK-321). It never raises. In order:

1. Arguments: every one is checked before anything is read; a wrong one gives "refused" with step "argument".
2. The log: read_log(root) is called once, with the default writer.read_log looked up at call time. A call that raises,
   or gives a value that is not bytes, gives step "log"; a log longer than MAX_TRIGGER_LOG_BYTES gives step
   "bound" before anything else is read (task TASK-315).
3. One counting read wraps the given read (default gitread.run, looked up at call time) and is given to both callees.
   It counts the calls and the bytes of each result's out. Once MAX_TRIGGER_READS calls have been made or more than
   MAX_TRIGGER_BYTES bytes counted, every later call is refused with a fixed result and the given read is not called.
4. reconcile_values.values_at(repo, trigger_commit, log, read=<the counting read>, max_tasks=max_tasks). A refusal of
   it is passed on unchanged with step "values", a missing or refused constitution of a project among them, so a start
   ends there with the launcher's reason "stale_trigger" (task TASK-385; but where a project without one of its own
   holds the evaluation policy and the decision matrix, reconcile_values takes the articles from the policy and does not
   read the fixed constitution, so one that is missing, was not read or is out of form ends a start later, with the
   reason "inputs"; without the matrix it ends here, with "stale_trigger"); a refused read gives step "bound"; an
   explicit empty list of articles gives step "articles", since it would make the drift check silent, unless it is
   the statement of a project's own constitution that it has none (task TASK-385; project_constitution). An uncovered
   entry for the decision matrix (ref "intent_current"), or an entry "intent_current, <path>: <why>" whose why is
   neither "no_row" nor a text ending " is missing" (the intent file or its content could not be read or decoded, or the
   matrix does not map it: form, revisions, entity, argument; a missing intent file, whose why ends " is missing", is
   not of this class), gives step "values" (task TASK-315): INTENT_FINDING, then at most 19 of those details. An entry
   "intent_current, <path>: <why>" whose why is exactly "no_row" or ends " is missing" does not refuse step
   "values": it stays in values_uncovered, and what reaches stale.stale, through reconcile.reconcile, is the
   entity's absence from the task's intent_current (reconcile_values.values_at leaves the entity out).
5. reconcile.reconcile(root, repo, trigger_commit, <the values>, <rule_results>, recorder, now, max_commits, read=<the counting
   read>, read_log=<a stand-in that gives the same log bytes>, append=<the given one>). It reads all of its Git facts
   before it appends, so a read refused for the bound makes it refuse before any append.

What it does not do: it makes no rule result (an article with none given stays uncovered "no rule
result"); it appends nothing itself; it reads no clock and no environment, opens no file but through the default
read_log, and starts no process but through the read.

Limits: the bound counts calls and the bytes of out, not time or the bytes of err, and the read that reaches the byte
bound keeps its bytes; values_at keeps every result it reads until it returns, so the byte bound is also about the
bound of that memory; the log is read once, but another writer may append before reconcile's appends (reconcile's own
limit); the articles come from values_at. The bounds were sized from a measurement
on real git with two DONE tasks (decision D-10148), not at the self-build's full count. MAX_TRIGGER_LOG_BYTES
(16777216, decision D-11004 (2)) bounds the log; a log of exactly that many bytes is accepted.

Its callers: launcher.start, step 3b4 (task TASK-315), which gives no rule result; and main_run.record (task
TASK-349), which gives the failed rules of a run of main with drift_only true, so that no evidence.stale event is
made. Both use the default max_tasks and max_commits.
"""
import datetime
import re

from aieos_bootstrap import gitread
from aieos_bootstrap import project_constitution
from aieos_bootstrap import reconcile
from aieos_bootstrap import reconcile_values
from aieos_bootstrap import writer

MAX_TRIGGER_READS = 50000
MAX_TRIGGER_BYTES = 335544320
MAX_TRIGGER_LOG_BYTES = 16777216
BOUND_ERROR = 'bound: the call crossed the bound of the trigger on reads or bytes'
BOUND_FINDING = 'bound: the reads or the bytes of the call crossed MAX_TRIGGER_READS or MAX_TRIGGER_BYTES'
LOG_BOUND_FINDING = 'bound: the log is longer than MAX_TRIGGER_LOG_BYTES, so nothing else is read'
INTENT_FINDING = ('values: the decision matrix, or an intent file or its content, could not be read or decoded, '
                  'or the matrix does not map it')
_INTENT = 'intent_current, '
EMPTY_ARTICLES = 'articles: the policy gives an empty list of articles, so the drift check would be silent'

_COMMIT = re.compile(r'[0-9a-f]{40}|[0-9a-f]{64}')
_ZERO = datetime.timedelta(0)


class _Counter:
    """The given read behind a count of calls and of the bytes of out, in gitread.run's form."""

    def __init__(self, read):
        self.read = read
        self.reads = 0
        self.bytes = 0
        self.crossed = False

    def __call__(self, repo, args, timeout=30):
        if self.reads >= MAX_TRIGGER_READS or self.bytes > MAX_TRIGGER_BYTES:
            self.crossed = True
            return {'exit': None, 'out': b'', 'err': b'', 'error': BOUND_ERROR}
        self.reads += 1
        got = self.read(repo, args, timeout)
        out = got.get('out') if isinstance(got, dict) else None
        if isinstance(out, bytes):
            self.bytes += len(out)
        return got


def _result(result, step, findings, uncovered=(), recon=None, values=None):
    return {'result': result, 'step': step, 'findings': list(findings), 'values_uncovered': list(uncovered),
            'reconcile': recon, 'values': values}


def _argument_findings(root, repo, trigger_commit, recorder, now, read, read_log, append, max_tasks, max_commits):
    found = []
    for name, value in (('root', root), ('repo', repo), ('recorder', recorder)):
        if type(value) is not str or value == '':
            found.append('argument: %s is not a non-empty str' % name)
    if type(trigger_commit) is not str or _COMMIT.fullmatch(trigger_commit) is None:
        found.append('argument: trigger_commit is not 40 or 64 lowercase hexadecimal characters')
    if not (isinstance(now, datetime.datetime) and now.tzinfo is not None and now.utcoffset() == _ZERO):
        found.append('argument: now is not a timezone-aware datetime in UTC')
    for name, value in (('read', read), ('read_log', read_log), ('append', append)):
        if value is not None and not callable(value):
            found.append('argument: %s is neither None nor callable' % name)
    for name, value in (('max_tasks', max_tasks), ('max_commits', max_commits)):
        if type(value) is not int or not 1 <= value <= 10000:
            found.append('argument: %s is not an int from 1 to 10000' % name)
    return found


def _intent_failures(uncovered):
    """The details of values_at's uncovered entries that refuse step "values" (TASK-315, D3): (a) ref
    "intent_current" (the decision matrix could not be read); (b) a detail "intent_current, <path>: <why>" whose why
    is neither exactly "no_row" nor a text ending " is missing" (an intent file or its content could not be read or
    decoded, or the matrix does not map it: form, revisions, entity, argument; a missing intent file, whose why ends
    " is missing", is not (b)); a detail with no ": " after the prefix counts as (b)."""
    bad = []
    for entry in uncovered if isinstance(uncovered, list) else []:
        if not isinstance(entry, dict):
            continue
        detail = entry.get('detail')
        text = detail if isinstance(detail, str) else type(detail).__name__
        if entry.get('ref') == 'intent_current':
            bad.append(text)
        elif text.startswith(_INTENT):
            why = text[len(_INTENT):].partition(': ')[2]
            if why != 'no_row' and not why.endswith(' is missing'):
                bad.append(text)
    return bad


def run_trigger(root, repo, trigger_commit, recorder, now, read=None, read_log=None, append=None, max_tasks=1000,
                max_commits=1000, rule_results=(), drift_only=False):
    """The composing step of the stale-evidence trigger; a mapping with exactly the keys of _result."""
    step = 'argument'
    try:
        found = _argument_findings(root, repo, trigger_commit, recorder, now, read, read_log, append, max_tasks,
                                   max_commits)
        if not (type(rule_results) in (list, tuple) and all(isinstance(r, dict) for r in rule_results)):
            found.append('argument: rule_results is not a list or tuple of mappings')
        if type(drift_only) is not bool:
            found.append('argument: drift_only is not a bool')
        if found:
            return _result('refused', 'argument', found)
        step = 'log'
        reader = writer.read_log if read_log is None else read_log
        try:
            log = reader(root)
        except Exception as exc:
            return _result('refused', 'log', ['log: read_log raised %s' % type(exc).__name__])
        if type(log) is not bytes:
            return _result('refused', 'log', ['log: read_log gave %s, not bytes' % type(log).__name__])
        if len(log) > MAX_TRIGGER_LOG_BYTES:
            return _result('refused', 'bound', [LOG_BOUND_FINDING])
        step = 'values'
        counter = _Counter(gitread.run if read is None else read)
        got = reconcile_values.values_at(repo, trigger_commit, log, read=counter, max_tasks=max_tasks)
        if counter.crossed:
            return _result('refused', 'bound', [BOUND_FINDING])
        if type(got) is not dict or got.get('result') not in ('present', 'refused'):
            return _result('refused', 'values', ['values: values_at gave an answer out of form'])
        if got['result'] == 'refused':
            return _result('refused', 'values', got['findings'])
        values = got['values']
        uncovered = got['uncovered']
        bad = _intent_failures(uncovered)
        if bad:
            return _result('refused', 'values', ([INTENT_FINDING] + bad)[:20], uncovered)
        if type(values) is not dict or type(values.get('articles')) is not list:
            return _result('refused', 'values', ['values: values_at gave values out of form'], uncovered)
        step = 'articles'
        if values['articles'] == []:
            own = project_constitution.read(repo, trigger_commit, counter)
            if counter.crossed:
                return _result('refused', 'bound', [BOUND_FINDING], uncovered)
            if own['result'] != 'present':
                return _result('refused', 'articles', [EMPTY_ARTICLES], uncovered)
        step = 'reconcile'
        extra = {'drift_only': True} if drift_only else {}
        out = reconcile.reconcile(root, repo, trigger_commit, values, list(rule_results), recorder, now, max_commits,
                                  read=counter, read_log=lambda _root: log, append=append, **extra)
        if type(out) is not dict:
            return _result('refused', 'reconcile', ['reconcile: reconcile gave an answer out of form'], uncovered)
        if counter.crossed:
            return _result('refused', 'bound', [BOUND_FINDING] + list(out['findings']), uncovered, out)
        if out['result'] == 'reconciled':
            return _result('reconciled', None, [], uncovered, out, values)
        return _result('refused', 'reconcile', out['findings'], uncovered, out)
    except Exception as exc:
        return _result('refused', step, ['run_trigger: an unexpected %s' % type(exc).__name__])
