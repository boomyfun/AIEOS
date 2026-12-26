"""The failed rules of one CI run of main, given to the drift check (task TASK-349; DEF-0030; specification 4 section 7
item 1).

``record(root, repo, run_id, recorder, now, connect=None)`` returns a mapping with exactly the keys of RESULT_KEYS:
result ("done" or "refused") and, each a list of strs, findings, appended, duplicate, already, passed, unjudged and
unrecorded. In order: the run is read once with ci_read.read_run; it must be a completed push run of this repository's
check workflow on main, and its head must lie on the first-parent line of refs/heads/main (at most MAX_LINE commits
compared); a mapped step name found twice refuses. The mapped steps whose conclusion is failure become rule results
of the head, and stale_trigger.run_trigger is called once with them and drift_only true, so that a failed rule whose
article applies to the head is a violation.detected and nothing else is appended. A success gives the trigger no record; its
article is listed in passed. The other caller of run_trigger is the launcher, which gives it no rule result. A mapped
step that is absent or has another conclusion is listed in unjudged. A failed
article with no violation event (appended, duplicate or held by a task record) is listed in unrecorded with why. A
refused trigger may have appended a part of the events before it stopped: those it reports as appended, duplicate or
already held are listed as in a done answer, and every other failed article is in unrecorded.

Limits: main's CI runs on the tip of a push only. A step that reads the tip alone does not judge a commit inside a
push; the SEC-002 step reads every pushed commit, and its failure is recorded against the tip. A step that concludes
failure is taken as a failed rule, also when it failed because an earlier step left it nothing to read. The drift check
asks whether an article's scope meets the paths of the head commit alone; a failed rule whose article does not meet them
records nothing, is listed in unrecorded, and the command exits 1. The command judges constitution drift only: it appends
no evidence.stale, which stays with the launch. Nothing runs this on its own. A violation's
subject is the run's head, not the commit that introduced it. A run that was started again holds the jobs of every
attempt, and it is refused when a mapped step name then comes twice. Each real use reads an external service and is its
own decision.
"""
import hashlib

from aieos_bootstrap import ci_read
from aieos_bootstrap import drift
from aieos_bootstrap import gitread
from aieos_bootstrap import reconcile
from aieos_bootstrap import stale_trigger

WORKFLOW = '.github/workflows/aieos-checks.yml'
BASE = 'refs/heads/main'
MAX_LINE = 1000
RUN_ID = '[1-9][0-9]{0,19}'
STEP_ARTICLES = {"SEC-002 pattern rules (every commit's added lines)": ['SEC-002'], 'INV-001 verdict': ['INV-001'],
                 'INV-002 verdict': ['INV-002'], 'INV-004 verdict': ['INV-004']}
RESULT_KEYS = ('result', 'findings', 'appended', 'duplicate', 'already', 'passed', 'unjudged', 'unrecorded')


def _answer(result, findings=(), **lists):
    out = {key: list(lists.get(key, ())) for key in RESULT_KEYS[1:]}
    out['findings'] = list(findings)
    out['result'] = result
    return out


def _on_main(repo, head):
    """True when head is on the first-parent line of BASE, else a finding text."""
    got = gitread.run(repo, ['rev-parse', '--verify', '--end-of-options', BASE])
    current = got['out'].decode('ascii', 'replace').strip() if got['error'] is None and got['exit'] == 0 else ''
    if gitread.OBJECT_ID.fullmatch(current) is None:
        return 'main_run: git gave no commit for %s' % BASE
    for _ in range(MAX_LINE):
        if current == head:
            return True
        got = gitread.run(repo, ['cat-file', '-p', current])
        if got['error'] is not None or got['exit'] != 0:
            return 'main_run: git could not read a commit of %s' % BASE
        parsed = gitread.parse_commit(got['out'])
        if parsed['error'] is not None:
            return 'main_run: a commit of %s is out of form' % BASE
        if not parsed['parents']:
            break
        current = parsed['parents'][0]
    return 'main_run: the run head is not on the first-parent line of %s' % BASE


def _event_id(head, art):
    """The id drift.violations gives the violation of an article at a head."""
    return hashlib.sha256('\n'.join((drift.EVENT_TYPE, head, art)).encode('utf-8')).hexdigest()


def record(root, repo, run_id, recorder, now, connect=None):
    """Read one run and record its failed rules; never raises an Exception."""
    try:
        return _record(root, repo, run_id, recorder, now, connect)
    except Exception as exc:
        return _answer('refused', ['main_run: an unexpected %s' % type(exc).__name__])


def _record(root, repo, run_id, recorder, now, connect):
    got = ci_read.read_run(run_id, connect)
    if got['result'] != 'read':
        return _answer('refused', ['main_run: the run was not read: %s' % got['reason']])
    run = got['run']
    for key, want in (('head_branch', 'main'), ('event', 'push'), ('path', WORKFLOW), ('status', 'completed')):
        if run[key] != want:
            return _answer('refused', ['main_run: the run\'s %s is not %s' % (key, want)])
    head = run['head_sha']
    on_main = _on_main(repo, head)
    if on_main is not True:
        return _answer('refused', [on_main])
    steps = [{'name': s['name'], 'conclusion': s['conclusion']} for job in got['jobs'] for s in job['steps']
             if s['name'] in STEP_ARTICLES]
    names = [s['name'] for s in steps]
    if len(set(names)) != len(names):
        return _answer('refused', ['main_run: a mapped step name comes twice in the run'])
    made = reconcile.rule_results_from_steps(steps, STEP_ARTICLES, head, recorder)
    if made['error'] is not None:
        return _answer('refused', ['main_run: steps: %s' % made['error']])
    failed = [r for r in made['records'] if r['outcome'] == 'fail']
    passed = sorted(r['refers_to'] for r in made['records'] if r['outcome'] == 'pass')
    judged = {r['refers_to'] for r in made['records']}
    unjudged = sorted(a for arts in STEP_ARTICLES.values() for a in arts if a not in judged)
    out = stale_trigger.run_trigger(root, repo, head, recorder, now, rule_results=failed, drift_only=True)
    recon = out['reconcile']
    if out['result'] != 'reconciled':
        recon = recon if isinstance(recon, dict) else {'appended': [], 'duplicate': [], 'already': []}
        left = ['%s: the trigger refused, and no append of its event is confirmed' % art
                for art in sorted(r['refers_to'] for r in failed)
                if _event_id(head, art) not in set(recon['appended']) | set(recon['duplicate'])
                and art not in recon['already']]
        return _answer('refused', out['findings'], appended=recon['appended'], duplicate=recon['duplicate'],
                       already=recon['already'], passed=passed, unjudged=unjudged, unrecorded=left)
    held = set(recon['appended']) | set(recon['duplicate'])
    listed = {a['id'] for a in out['values']['articles']}
    merge = any(u['ref'] == head and u['detail'] == 'trigger is a merge' for u in recon['uncovered'])
    unrecorded = []
    for art in sorted(r['refers_to'] for r in failed):
        if _event_id(head, art) in held or art in recon['already']:
            continue
        why = ('the policy does not list the article' if art not in listed else
               'the run head is a merge' if merge else
               'the drift check gave no event for it at this head (its paths may not meet the article\'s scope)')
        unrecorded.append('%s: %s' % (art, why))
    return _answer('done', appended=recon['appended'], duplicate=recon['duplicate'], already=recon['already'],
                   passed=passed, unjudged=unjudged, unrecorded=unrecorded)
