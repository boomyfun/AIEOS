"""The anonymous reader of one CI run and its jobs (task TASK-197; DEF-0051; specification 2 section 6.2 (``ci_fetch``) and
section 10 point 11 rule (E), revision 17: "a re-fetch, made by the core or by a pinned check"; specification 7 section 3, the
re-fetch, revision 17; decisions D-8461, D-8462, D-8465, D-8466). Since task TASK-200 the command aieos evaluate calls
``read_run`` and appends each answer as a ``ci_fetch`` record; since task TASK-201 the evaluation takes facts from those records.

``read_run(run_id, connect=None)`` makes at most two GET requests to one fixed host over HTTPS, for the run and then for its jobs,
of one fixed repository, with no sign-in: no Authorization and no Cookie header is sent. It returns a mapping with exactly the keys
result ("read" or "refused"), reason, run and jobs. On "read" reason is None, run holds exactly id, head_sha, head_branch, event,
path, run_attempt, status and conclusion, and jobs is a list of mappings of exactly id, name, conclusion and steps (each step
exactly number, name and conclusion). On "refused" run and jobs are None and reason is one of argument, connect, status, size, json,
form and pages.

``fetch_value(run_id, answer)`` gives the value of the key ``ci_fetch``: ``run_id`` as canonical decimal text, then the four keys of
the answer; a run id that is not a positive integer, or an answer that is not a mapping of exactly those four keys, raises
ValueError. It takes the answer of ``read_run`` as it is: it checks the four keys, not their values. ``fetch_record_id(value)`` gives ``ci-fetch-<run_id>-<digest>``, the digest being the SHA-256 of the UTF-8 bytes of the
value written by ``json.dumps`` with ``sort_keys=True``, ``separators=(',', ':')`` and ``ensure_ascii=True``, so equal values give
equal ids. Both are pure; the command uses both, and the facts builder uses ``fetch_record_id``.

Fail closed: any status other than 200 (a redirect, 403 or 429 of the rate limit, 404 of an unknown or expired run), an answer over
the size bound, an answer that is not UTF-8 JSON in the expected form (a repeated key, NaN or Infinity, a text that UTF-8 cannot
encode and a step number repeated within a job among them), a job of another run or head commit, more jobs than one page holds or a
job count that differs from the jobs listed (both "pages"), or any Exception of the connection gives "refused"; nothing is retried
and nothing is guessed. The transport is the standard
library's HTTPSConnection: it follows no redirect, reads no proxy variable and verifies the server certificate by default; this
module passes it no context. It writes nothing and holds no credential.

``connect`` is a function of no argument that returns a connection with request, getresponse and close; the default makes the real
one. Tests pass a stand-in, so no test touches the network. Each real call of this module is a use of an external service, which is
its own decision (decision-matrix row A73).

Limits: TIMEOUT bounds each socket operation, not the whole time of a call; the reads work only while the repository is public; 60
requests an hour per address without a sign-in; a run older than the service keeps gives "refused"; the jobs of every attempt count against one page of 100; the logs of a run cannot be read without
a sign-in, so the run's detect line is not read here; the answer is the service's statement.
"""
import hashlib
import http.client
import json

HOST = 'api.github.com'
# The owner account that the decision matrix records (row A24) and this repository's own name.
REPOSITORY = 'boomyfun/AIEOS'
TIMEOUT = 30
LIMIT = 2000000
PER_PAGE = 100
_HEADERS = {'User-Agent': 'aieos', 'Accept': 'application/vnd.github+json'}
_HEX = frozenset('0123456789abcdef')


class _Refused(Exception):
    pass


def _connection():
    return http.client.HTTPSConnection(HOST, timeout=TIMEOUT)


def _positive(value):
    return type(value) is int and 0 < value < 2 ** 63


def _text(value):
    if type(value) is not str or value == '':
        return False
    try:
        value.encode('utf-8')
    except UnicodeEncodeError:
        return False
    return True


def _pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError('a repeated key')
        out[key] = value
    return out


def _constant(name):
    raise ValueError('not JSON: ' + name)


def _get(connect, path):
    try:
        conn = connect()
        try:
            conn.request('GET', path, headers=dict(_HEADERS))
            response = conn.getresponse()
            status = response.status
            body = response.read(LIMIT + 1)
        finally:
            conn.close()
    except Exception:
        raise _Refused('connect')
    if status != 200:
        raise _Refused('status')
    if not isinstance(body, bytes) or len(body) > LIMIT:
        raise _Refused('size')
    try:
        value = json.loads(body.decode('utf-8'), object_pairs_hook=_pairs, parse_constant=_constant)
    except (ValueError, RecursionError):
        raise _Refused('json')
    if not isinstance(value, dict):
        raise _Refused('form')
    return value


def _conclusion(value):
    return value is None or _text(value)


def _run(answer, run_id):
    head = answer.get('head_sha')
    repository = answer.get('repository')
    if (answer.get('id') != run_id or type(answer.get('id')) is not int or not _text(head) or len(head) != 40
            or not set(head) <= _HEX or not _text(answer.get('head_branch')) or not _text(answer.get('event'))
            or not _text(answer.get('path'))
            or not _positive(answer.get('run_attempt')) or not _text(answer.get('status'))
            or not _conclusion(answer.get('conclusion')) or not isinstance(repository, dict)
            or repository.get('full_name') != REPOSITORY):
        raise _Refused('form')
    return {key: answer.get(key)
            for key in ('id', 'head_sha', 'head_branch', 'event', 'path', 'run_attempt', 'status', 'conclusion')}


def _step(step):
    if (not isinstance(step, dict) or not _positive(step.get('number')) or not _text(step.get('name'))
            or not _conclusion(step.get('conclusion'))):
        raise _Refused('form')
    return {key: step.get(key) for key in ('number', 'name', 'conclusion')}


def _jobs(answer, run_id, head):
    total, jobs = answer.get('total_count'), answer.get('jobs')
    if type(total) is not int or total < 0 or not isinstance(jobs, list):
        raise _Refused('form')
    if total != len(jobs) or total > PER_PAGE:
        raise _Refused('pages')
    out, seen = [], set()
    for job in jobs:
        if (not isinstance(job, dict) or not _positive(job.get('id')) or type(job.get('run_id')) is not int
                or job.get('run_id') != run_id or job.get('head_sha') != head or not _text(job.get('name'))
                or not _conclusion(job.get('conclusion')) or not isinstance(job.get('steps'), list) or job.get('id') in seen):
            raise _Refused('form')
        seen.add(job['id'])
        steps = [_step(s) for s in job['steps']]
        if len({s['number'] for s in steps}) != len(steps):
            raise _Refused('form')
        out.append({'id': job['id'], 'name': job['name'], 'conclusion': job.get('conclusion'), 'steps': steps})
    return out


def _answer(result, reason, run, jobs):
    return {'result': result, 'reason': reason, 'run': run, 'jobs': jobs}


def fetch_value(run_id, answer):
    """The value of the key ci_fetch for one answer of read_run."""
    if not _positive(run_id) or type(answer) is not dict or set(answer) != {'result', 'reason', 'run', 'jobs'}:
        raise ValueError('not a run id and an answer of read_run')
    return {'run_id': str(run_id), 'result': answer['result'], 'reason': answer['reason'], 'run': answer['run'],
            'jobs': answer['jobs']}


def fetch_record_id(value):
    """The record_id of the ci_fetch record of one value of the key ci_fetch."""
    text = json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True)
    return 'ci-fetch-' + value['run_id'] + '-' + hashlib.sha256(text.encode('utf-8')).hexdigest()


def read_run(run_id, connect=None):
    """The run and the jobs of one run id of the fixed repository, or a refusal; never raises an Exception."""
    try:
        if not _positive(run_id) or not (connect is None or callable(connect)):
            return _answer('refused', 'argument', None, None)
        connect = _connection if connect is None else connect
        base = '/repos/' + REPOSITORY + '/actions/runs/' + str(run_id)
        run = _run(_get(connect, base), run_id)
        jobs = _jobs(_get(connect, base + '/jobs?filter=all&per_page=' + str(PER_PAGE)), run_id, run['head_sha'])
        return _answer('read', None, run, jobs)
    except _Refused as refused:
        return _answer('refused', str(refused), None, None)
    except Exception:
        return _answer('refused', 'form', None, None)
