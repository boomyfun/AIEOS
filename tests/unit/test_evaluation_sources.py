"""Unit tests of aieos_bootstrap.evaluation_sources (TASK-158, BT3b-2c-1): the loader of the evaluation sources
(load_sources), the pin of the governor hash (pinned_governor) and the JSON parser (parse_json); the six new entries of
evaluation_policy.EVIDENCE_DEFINING_PATHS and their effect on evaluation_derive.evidence_comparison; and
evaluate_command.evaluate at level L2 (TASK-367).

Every Git answer comes from a stand-in read over objects held in memory; the three files of the policy come from this
repository's working tree through pathlib's read_bytes; no test here runs Git, writes a file or makes a temporary folder.
"""

import ast
import copy
import datetime
import hashlib
import json
import pathlib
import sys
import unittest
from unittest import mock

from aieos_bootstrap import (base_files, base_inputs, eval_inputs, evaluate_command, evaluation,
                             evaluation_derive, evaluation_intake, evaluation_policy, evaluation_sources, eventlog,
                             gate_records, gitread, governor, intent_map, project_rules, records, scope_reconcile,
                             writer)

HERE = pathlib.Path(__file__).resolve()
ROOT = str(HERE.parents[2])
SRC = HERE.parents[2] / 'src' / 'aieos_bootstrap' / 'evaluation_sources.py'
ES = evaluation_sources
NEW6 = ('src/aieos_bootstrap/evaluation_sources.py', 'src/aieos_bootstrap/scope_reconcile.py',
        'src/aieos_bootstrap/base_inputs.py', 'src/aieos_bootstrap/base_files.py', 'src/aieos_bootstrap/evaluation.py',
        'src/aieos_bootstrap/ci_evidence.py')
POLICY = 'docs/specs/evaluation-policy-gov-aieos.md'
RISK = 'docs/specs/risk-rules-gov-aieos.md'
GOVERNOR = 'src/aieos_bootstrap/governor.py'
STAMP = '2026-01-01T00:00:00.1234567Z'
TASK = 'TASK-158'
KEYS = ('intent_versions', 'owner_kept_rules', 'articles', 'default_profiles', 'requirement_profiles',
        'evidence_comparison', 'delegation', 'auto_accept', 'level_version', 'ruleset_version', 'policy_version',
        'risk_rules')


def file_text(path):
    return (HERE.parents[2] / path).read_bytes().decode('utf-8').replace('\r\n', '\n')


REAL = {POLICY: file_text(POLICY), RISK: file_text(RISK), GOVERNOR: file_text(GOVERNOR)}
PIN = hashlib.sha256(REAL[GOVERNOR].encode('utf-8')).hexdigest()


def gid(kind, data):
    return hashlib.sha1(b'%s %d\x00' % (kind.encode('ascii'), len(data)) + data, usedforsecurity=False).hexdigest()


PATHS3 = {'tests/b.py': 'b', 'src/a.py': 'a', 'tests/c.py': 'c'}


def ok(out):
    return {'exit': 0, 'out': out, 'err': b'', 'error': None}


def failed(code=128):
    return {'exit': code, 'out': b'', 'err': b'fatal', 'error': None}


def _raw_tree(listing):
    """The raw bytes of a tree, from the text listing that this module's stand-in holds (task TASK-250: evaluation reads
    a tree with "cat-file -t" and "cat-file tree")."""
    out = b''
    for line in listing.split(b'\n'):
        if line:
            head, name = line.split(b'\t', 1)
            mode, _, ident = head.split(b' ')
            out += mode.lstrip(b'0') + b' ' + name + b'\0' + bytes.fromhex(ident.decode('ascii'))
    return out


class Git:
    """A stand-in for gitread.run over objects held in memory: ids are Git's own hashes of the objects."""

    def __init__(self):
        self.objects = {}
        self.diffs = {}
        self.calls = []
        self.override = {}

    def put(self, kind, data):
        oid = gid(kind, data)
        self.objects[oid] = (kind, data)
        return oid

    def tree_of(self, files):
        top = {}
        for path, text in files.items():
            parts = path.split('/')
            d = top
            for part in parts[:-1]:
                d = d.setdefault(part, {})
            d[parts[-1]] = text

        def make(d):
            entries = []
            for name, value in d.items():
                if isinstance(value, dict):
                    entries.append(('040000', 'tree', make(value), name))
                elif isinstance(value, tuple):
                    entries.append((value[0], 'blob', self.put('blob', value[1]), name))
                else:
                    data = value if isinstance(value, bytes) else value.encode('utf-8')
                    entries.append(('100644', 'blob', self.put('blob', data), name))
            return self.put('tree', ''.join('%s %s %s\t%s\n' % e for e in entries).encode('utf-8'))
        return make(top)

    def commit(self, tree, parents=(), message='m\n'):
        head = 'tree %s\n' % tree + ''.join('parent %s\n' % p for p in parents)
        text = head + 'author A B 1 +0000\ncommitter A B 1 +0000\n\n' + message
        return self.put('commit', text.encode('utf-8'))

    def __call__(self, repo, args, timeout=None):
        self.calls.append((repo, list(args), timeout))
        key = tuple(args)
        if key in self.override:
            value = self.override[key]
            if isinstance(value, BaseException):
                raise value
            return value
        oid = args[-1]
        if args[0] == 'rev-parse':
            return ok((oid + '\n').encode('ascii')) if oid in self.objects else failed()
        if args[:2] == ['cat-file', '-t'] and oid in self.objects:
            return ok((self.objects[oid][0] + '\n').encode('ascii'))
        if args[:2] == ['cat-file', '-p'] and oid in self.objects:
            return ok(self.objects[oid][1])
        if args[:2] == ['cat-file', 'tree'] and oid in self.objects:
            return ok(_raw_tree(self.objects[oid][1]))
        if args[0] == 'diff-tree' and oid in self.diffs:
            return ok(self.diffs[oid])
        return failed()

    def commands(self, name):
        return [c for c in self.calls if c[1][0] == name]


def message_of(task=TASK, body='work'):
    return '%s\n\nAIEOS-Task: %s\n' % (body, task)


CONTRACT_PATH = 'docs/tasks/%s.yaml' % TASK


def contract_text(state=''):
    """A contract of TASK in the fixed YAML subset; state is the text of its input_state block, or '' for none."""
    return ('task: %s\ncontract_version: v1\ntraces_to:\n  - docs/a.md\nwrite_set:\n  paths:\n    - src/x.py\n'
            'read_set:\n  paths:\n    - src/x.py\nacceptance_criteria:\n  - AC1: x\n%s' % (TASK, state))


def scenario(files=None, changed=('src/x.py', 'tests/y.py'), parents=1, contract=contract_text()):
    """A stand-in with a policy commit (the three files) and a task commit on it that holds the contract file (none when
    contract is None); returns (git, policy_ref, evaluated)."""
    g = Git()
    base = dict(REAL) if files is None else files
    p = g.commit(g.tree_of(base), message='policy\n')
    tip = p
    extra = {} if contract is None else {CONTRACT_PATH: contract}
    for n in range(parents):
        c = g.commit(g.tree_of(dict(dict.fromkeys(changed + ('docs/a.md',), 'x'), **dict(base, **dict(extra, **{'f%d.txt' % n: 'x'})))), parents=(tip,),
                     message=message_of(body='work %d' % n))
        g.diffs[c] = b''.join(name.encode('utf-8') + b'\x00' for name in changed)
        tip = c
    return g, p, tip


def pin_line(value=PIN, job='checks', step='Run', stamp=STAMP, name='AIEOS_PINNED_GOVERNOR', lead='  '):
    return '%s\t%s\t%s %s%s: %s' % (job, step, stamp, lead, name, value)


def log_of(*lines):
    return '\n'.join(lines) + '\n'


GOOD_LOG = log_of('checks\tSet up job\t' + STAMP + ' Current runner version', pin_line(),
                  'native\tRun\t' + STAMP + ' something else')


# The partial form of the four whole logs saved from the CI runs of TASK-158 (sizes and sha256 of the whole logs: AC3 (ii)), made by script:
# the first three lines and every line that holds the pin name (22 echo lines and 4 source lines with ANSI escapes), each kept as saved.
SAVED_PIN = '2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f'
PARTIAL_LOGS = (
    ('log_44906005836.txt', [
        "checks\tSet up job\t\ufeff2026-11-21T12:52:01.3572254Z Current runner version: '2.338.2'",
        'checks\tSet up job\t2026-11-21T12:52:01.3591374Z ##[group]Runner Image Provisioner',
        'checks\tSet up job\t2026-11-21T12:52:01.3592055Z Hosted Compute Agent',
        'checks\tFetch the pushed commit, its history and main (no third-party action, no token)\t2026-11-21T12:52:03.3071045Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tG0 task detection (the contract commit on main)\t2026-11-21T12:52:04.8959388Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tCollect the pushed commits and their changed paths\t2026-11-21T12:52:04.9358928Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        "checks\tSEC-001 secret scan (tip tree; every commit's message, file names and added lines)\t2026-11-21T12:52:04.9641666Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f",
        "checks\tSEC-002 pattern rules (every commit's added lines)\t2026-11-21T12:52:05.4049707Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f",
        'checks\tSEC-003 record (changes under .github/)\t2026-11-21T12:52:05.4168799Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tGOV-003 evaluator paths (reports an evaluator change)\t2026-11-21T12:52:05.4291394Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tOPS-002 owner-kept paths\t2026-11-21T12:52:05.4545922Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tINV-010 replay\t2026-11-21T12:52:05.4793178Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tG0 scope (V0)\t2026-11-21T12:52:06.9961711Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        "checks\tconformance base run (V1; the runner, its inputs and any governor from the base)\t2026-11-21T12:52:07.0259824Z \x1b[36;1m#              AIEOS_PINNED_GOVERNOR is empty) the step reports and does not fail on the run's outcome; with one pinned,\x1b[0m",
        "checks\tconformance base run (V1; the runner, its inputs and any governor from the base)\t2026-11-21T12:52:07.0283985Z \x1b[36;1mPINNED = os.environ.get('AIEOS_PINNED_GOVERNOR', '')\x1b[0m",
        'checks\tconformance base run (V1; the runner, its inputs and any governor from the base)\t2026-11-21T12:52:07.0399237Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        "checks\tconformance candidate run (advisory; the base inputs with the head's governor files)\t2026-11-21T12:52:07.0728541Z \x1b[36;1m#              AIEOS_PINNED_GOVERNOR is empty) the step reports and does not fail on the run's outcome; with one pinned,\x1b[0m",
        "checks\tconformance candidate run (advisory; the base inputs with the head's governor files)\t2026-11-21T12:52:07.0753407Z \x1b[36;1mPINNED = os.environ.get('AIEOS_PINNED_GOVERNOR', '')\x1b[0m",
        "checks\tconformance candidate run (advisory; the base inputs with the head's governor files)\t2026-11-21T12:52:07.0871473Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f",
        'checks\tG1 build\t2026-11-21T12:52:07.1210680Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tunit_test\t2026-11-21T12:52:07.1296589Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tintegration_test\t2026-11-21T12:52:07.1380362Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tproperty_test\t2026-11-21T12:52:07.1463412Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tGOV-003 evaluator lists equal\t2026-11-21T12:52:07.1553230Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tdeterministic_rule (INV-001, INV-002, INV-004)\t2026-11-21T12:52:07.2050355Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tOPS-003 pattern rules\t2026-11-21T12:52:07.2596328Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tstatic_security_analysis (bandit, every package pinned by version and hash)\t2026-11-21T12:52:07.2892259Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tlint (pyflakes 4.0.3, pinned by version and hash)\t2026-11-21T12:52:07.2973423Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tGOV-003 base tests (report only)\t2026-11-21T12:52:07.3058706Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f'
    ]),
    ('log_44906763551.txt', [
        "checks\tSet up job\t\ufeff2026-11-21T13:01:31.8375469Z Current runner version: '2.338.2'",
        'checks\tSet up job\t2026-11-21T13:01:31.8402263Z ##[group]Runner Image Provisioner',
        'checks\tSet up job\t2026-11-21T13:01:31.8403199Z Hosted Compute Agent',
        'checks\tFetch the pushed commit, its history and main (no third-party action, no token)\t2026-11-21T13:01:33.1236317Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tG0 task detection (the contract commit on main)\t2026-11-21T13:01:34.8927199Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tCollect the pushed commits and their changed paths\t2026-11-21T13:01:34.9309525Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        "checks\tSEC-001 secret scan (tip tree; every commit's message, file names and added lines)\t2026-11-21T13:01:34.9631909Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f",
        "checks\tSEC-002 pattern rules (every commit's added lines)\t2026-11-21T13:01:35.4139763Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f",
        'checks\tSEC-003 record (changes under .github/)\t2026-11-21T13:01:35.4256471Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tGOV-003 evaluator paths (reports an evaluator change)\t2026-11-21T13:01:35.4380230Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tOPS-002 owner-kept paths\t2026-11-21T13:01:35.4635313Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tINV-010 replay\t2026-11-21T13:01:35.4883747Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tG0 scope (V0)\t2026-11-21T13:01:37.0073812Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        "checks\tconformance base run (V1; the runner, its inputs and any governor from the base)\t2026-11-21T13:01:37.0371877Z \x1b[36;1m#              AIEOS_PINNED_GOVERNOR is empty) the step reports and does not fail on the run's outcome; with one pinned,\x1b[0m",
        "checks\tconformance base run (V1; the runner, its inputs and any governor from the base)\t2026-11-21T13:01:37.0397288Z \x1b[36;1mPINNED = os.environ.get('AIEOS_PINNED_GOVERNOR', '')\x1b[0m",
        'checks\tconformance base run (V1; the runner, its inputs and any governor from the base)\t2026-11-21T13:01:37.0519818Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        "checks\tconformance candidate run (advisory; the base inputs with the head's governor files)\t2026-11-21T13:01:37.0903977Z \x1b[36;1m#              AIEOS_PINNED_GOVERNOR is empty) the step reports and does not fail on the run's outcome; with one pinned,\x1b[0m",
        "checks\tconformance candidate run (advisory; the base inputs with the head's governor files)\t2026-11-21T13:01:37.0930107Z \x1b[36;1mPINNED = os.environ.get('AIEOS_PINNED_GOVERNOR', '')\x1b[0m",
        "checks\tconformance candidate run (advisory; the base inputs with the head's governor files)\t2026-11-21T13:01:37.1051148Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f",
        'checks\tG1 build\t2026-11-21T13:01:37.1379804Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tunit_test\t2026-11-21T13:01:37.1467324Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tintegration_test\t2026-11-21T13:01:37.1550752Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tproperty_test\t2026-11-21T13:01:37.1634219Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tGOV-003 evaluator lists equal\t2026-11-21T13:01:37.1724036Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tdeterministic_rule (INV-001, INV-002, INV-004)\t2026-11-21T13:01:37.2342017Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tOPS-003 pattern rules\t2026-11-21T13:01:37.2745927Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tstatic_security_analysis (bandit, every package pinned by version and hash)\t2026-11-21T13:01:37.3249170Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tlint (pyflakes 4.0.3, pinned by version and hash)\t2026-11-21T13:01:37.3332370Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tGOV-003 base tests (report only)\t2026-11-21T13:01:37.3419737Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f'
    ]),
    ('log_44909901732.txt', [
        "checks\tSet up job\t\ufeff2026-11-21T13:38:57.6001784Z Current runner version: '2.338.2'",
        'checks\tSet up job\t2026-11-21T13:38:57.6020617Z ##[group]Runner Image Provisioner',
        'checks\tSet up job\t2026-11-21T13:38:57.6021329Z Hosted Compute Agent',
        'checks\tFetch the pushed commit, its history and main (no third-party action, no token)\t2026-11-21T13:38:59.4900175Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tG0 task detection (the contract commit on main)\t2026-11-21T13:39:01.3495096Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tCollect the pushed commits and their changed paths\t2026-11-21T13:39:01.4026284Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        "checks\tSEC-001 secret scan (tip tree; every commit's message, file names and added lines)\t2026-11-21T13:39:01.4302147Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f",
        "checks\tSEC-002 pattern rules (every commit's added lines)\t2026-11-21T13:39:01.8557656Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f",
        'checks\tSEC-003 record (changes under .github/)\t2026-11-21T13:39:01.8673623Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tGOV-003 evaluator paths (reports an evaluator change)\t2026-11-21T13:39:01.8794895Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tOPS-002 owner-kept paths\t2026-11-21T13:39:01.9049906Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tINV-010 replay\t2026-11-21T13:39:01.9288712Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tG0 scope (V0)\t2026-11-21T13:39:03.4274327Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        "checks\tconformance base run (V1; the runner, its inputs and any governor from the base)\t2026-11-21T13:39:03.4700245Z \x1b[36;1m#              AIEOS_PINNED_GOVERNOR is empty) the step reports and does not fail on the run's outcome; with one pinned,\x1b[0m",
        "checks\tconformance base run (V1; the runner, its inputs and any governor from the base)\t2026-11-21T13:39:03.4725560Z \x1b[36;1mPINNED = os.environ.get('AIEOS_PINNED_GOVERNOR', '')\x1b[0m",
        'checks\tconformance base run (V1; the runner, its inputs and any governor from the base)\t2026-11-21T13:39:03.4846587Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        "checks\tconformance candidate run (advisory; the base inputs with the head's governor files)\t2026-11-21T13:39:03.8529155Z \x1b[36;1m#              AIEOS_PINNED_GOVERNOR is empty) the step reports and does not fail on the run's outcome; with one pinned,\x1b[0m",
        "checks\tconformance candidate run (advisory; the base inputs with the head's governor files)\t2026-11-21T13:39:03.8554511Z \x1b[36;1mPINNED = os.environ.get('AIEOS_PINNED_GOVERNOR', '')\x1b[0m",
        "checks\tconformance candidate run (advisory; the base inputs with the head's governor files)\t2026-11-21T13:39:03.8681703Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f",
        'checks\tG1 build\t2026-11-21T13:39:03.9111936Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tunit_test\t2026-11-21T13:39:04.6418964Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tintegration_test\t2026-11-21T13:39:46.4586803Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tproperty_test\t2026-11-21T13:40:17.8113088Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tGOV-003 evaluator lists equal\t2026-11-21T13:40:54.2928111Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tdeterministic_rule (INV-001, INV-002, INV-004)\t2026-11-21T13:40:54.3404155Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tOPS-003 pattern rules\t2026-11-21T13:40:56.6661589Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tstatic_security_analysis (bandit, every package pinned by version and hash)\t2026-11-21T13:40:57.2634604Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tlint (pyflakes 4.0.3, pinned by version and hash)\t2026-11-21T13:41:09.7645302Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tGOV-003 base tests (report only)\t2026-11-21T13:41:15.8828526Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f'
    ]),
    ('log_44911201609.txt', [
        "checks\tSet up job\t\ufeff2026-11-21T13:54:45.2594469Z Current runner version: '2.338.2'",
        'checks\tSet up job\t2026-11-21T13:54:45.2613280Z ##[group]Runner Image Provisioner',
        'checks\tSet up job\t2026-11-21T13:54:45.2613976Z Hosted Compute Agent',
        'checks\tFetch the pushed commit, its history and main (no third-party action, no token)\t2026-11-21T13:54:47.0420776Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tG0 task detection (the contract commit on main)\t2026-11-21T13:54:48.9881841Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tCollect the pushed commits and their changed paths\t2026-11-21T13:54:49.0353779Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        "checks\tSEC-001 secret scan (tip tree; every commit's message, file names and added lines)\t2026-11-21T13:54:49.0773455Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f",
        "checks\tSEC-002 pattern rules (every commit's added lines)\t2026-11-21T13:54:49.5174767Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f",
        'checks\tSEC-003 record (changes under .github/)\t2026-11-21T13:54:49.5313077Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tGOV-003 evaluator paths (reports an evaluator change)\t2026-11-21T13:54:49.5456891Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tOPS-002 owner-kept paths\t2026-11-21T13:54:49.5736877Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tINV-010 replay\t2026-11-21T13:54:49.6053935Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tG0 scope (V0)\t2026-11-21T13:54:51.1020001Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        "checks\tconformance base run (V1; the runner, its inputs and any governor from the base)\t2026-11-21T13:54:51.1339665Z \x1b[36;1m#              AIEOS_PINNED_GOVERNOR is empty) the step reports and does not fail on the run's outcome; with one pinned,\x1b[0m",
        "checks\tconformance base run (V1; the runner, its inputs and any governor from the base)\t2026-11-21T13:54:51.1364947Z \x1b[36;1mPINNED = os.environ.get('AIEOS_PINNED_GOVERNOR', '')\x1b[0m",
        'checks\tconformance base run (V1; the runner, its inputs and any governor from the base)\t2026-11-21T13:54:51.1491297Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        "checks\tconformance candidate run (advisory; the base inputs with the head's governor files)\t2026-11-21T13:54:51.5744127Z \x1b[36;1m#              AIEOS_PINNED_GOVERNOR is empty) the step reports and does not fail on the run's outcome; with one pinned,\x1b[0m",
        "checks\tconformance candidate run (advisory; the base inputs with the head's governor files)\t2026-11-21T13:54:51.5770261Z \x1b[36;1mPINNED = os.environ.get('AIEOS_PINNED_GOVERNOR', '')\x1b[0m",
        "checks\tconformance candidate run (advisory; the base inputs with the head's governor files)\t2026-11-21T13:54:51.5901445Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f",
        'checks\tG1 build\t2026-11-21T13:54:51.6263298Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tunit_test\t2026-11-21T13:54:51.6362917Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tintegration_test\t2026-11-21T13:54:51.6455777Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tproperty_test\t2026-11-21T13:54:51.6546784Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tGOV-003 evaluator lists equal\t2026-11-21T13:54:51.6644244Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tdeterministic_rule (INV-001, INV-002, INV-004)\t2026-11-21T13:54:51.7368324Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tOPS-003 pattern rules\t2026-11-21T13:54:51.7752727Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tstatic_security_analysis (bandit, every package pinned by version and hash)\t2026-11-21T13:54:51.8062868Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tlint (pyflakes 4.0.3, pinned by version and hash)\t2026-11-21T13:54:51.8159416Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f',
        'checks\tGOV-003 base tests (report only)\t2026-11-21T13:54:51.8264988Z   AIEOS_PINNED_GOVERNOR: 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f'
    ]),
)


def load(g=None, p=None, e=None, **over):
    if g is None:
        g, p, e = scenario()
    args = dict(repo=ROOT, policy_ref=p, evaluated_commit=e, task_id=TASK, ci_logs=[GOOD_LOG], read=g)
    args.update(over)
    return ES.load_sources(**args)


def reason_of(answer):
    return answer['findings'][0]['reason']


class Base(unittest.TestCase):
    def refused(self, answer, reason):
        self.assertEqual(answer['result'], 'refused')
        self.assertIsNone(answer['sources'])
        self.assertIsNone(answer['changed_paths'])
        self.assertEqual(answer['provenance'], [])
        self.assertEqual(len(answer['findings']), 1)
        self.assertEqual(set(answer['findings'][0]), {'reason', 'detail'})
        self.assertEqual(answer['findings'][0]['reason'], reason)
        self.assertIsInstance(answer['findings'][0]['detail'], str)
        self.assertLessEqual(len(answer['findings'][0]['detail']), 200)
        return answer['findings'][0]['detail']


class AC1TheEntries(unittest.TestCase):
    def test_the_six_entries_follow_the_derive_entry_in_this_order(self):
        paths = evaluation_policy.EVIDENCE_DEFINING_PATHS
        self.assertEqual(len(paths), 43)
        self.assertEqual(len(set(paths)), 43)
        self.assertEqual(paths[9], 'src/aieos_bootstrap/evaluation_derive.py')
        self.assertEqual(paths[10:22], NEW6 + ('src/aieos_bootstrap/evaluation_intake.py',
                                             'src/aieos_bootstrap/intent_map.py',
                                             'src/aieos_bootstrap/evaluate_command.py',
                                             'src/aieos_bootstrap/ci_read.py',
                                             'src/aieos_bootstrap/derived_facts.py',
                                             'src/aieos_bootstrap/derived_channel.py'))
        names = ('__init__', 'autonomy', 'contract_path', 'deferred_items', 'deferred_touch', 'eventlog',
                 'gate_records', 'gitread', 'intent_files', 'project_constitution', 'project_parts', 'project_rules',
                 'records', 'recovery', 'resume_check', 'scope_drift', 'writer')
        self.assertEqual(paths[22:], tuple('src/aieos_bootstrap/%s.py' % n for n in names)
                         + ('.aieos/intent/**', 'AIEOS-concept.md', 'docs/pre-genesis/measurement-protocol.md', 'docs/pre-genesis/measurements/**'))

    def test_each_entry_weakens_the_comparison_and_an_other_source_file_does_not(self):
        for path in NEW6:
            self.assertEqual(evaluation_derive.evidence_comparison([path]), {'weakens': True}, path)
            self.assertEqual(evaluation_derive.evidence_comparison([path.upper()]), {'weakens': True}, path)
        self.assertEqual(evaluation_derive.evidence_comparison(['src/aieos_bootstrap/other_module.py']), {'weakens': False})

    def test_the_mapper_entry_weakens_the_comparison_in_either_letter_case(self):
        path = 'src/aieos_bootstrap/intent_map.py'
        for text in (path, path.upper()):
            self.assertEqual(evaluation_derive.evidence_comparison([text]), {'weakens': True}, text)

    def test_the_public_names_exist(self):
        for name in ('load_sources', 'pinned_governor', 'parse_json'):
            self.assertTrue(callable(getattr(ES, name)), name)
        self.assertEqual(ES.POLICY_PATH, POLICY)
        self.assertEqual(ES.RISK_PATH, RISK)
        self.assertEqual(ES.RISK_PATH, scope_reconcile.POLICY_PATH)
        self.assertEqual(ES.GOVERNOR_PATH, GOVERNOR)
        self.assertEqual(ES.JOB, 'checks')


class AC2TheTwelveSources(Base):
    def test_the_answer_of_a_good_call(self):
        g, p, e = scenario()
        a = load(g, p, e)
        self.assertEqual(a['result'], 'present')
        self.assertEqual(a['findings'], [])
        self.assertEqual(set(a), {'result', 'sources', 'changed_paths', 'provenance', 'findings'})
        self.assertEqual(list(a['sources']), list(KEYS))
        self.assertEqual(list(a['sources']), list(eval_inputs._GAPS))
        self.assertIsNone(a['sources']['intent_versions'])
        for key in KEYS[1:]:
            self.assertIsNotNone(a['sources'][key], key)
        self.assertEqual(a['changed_paths'], ['src/x.py', 'tests/y.py'])
        self.assertEqual(a['sources']['evidence_comparison'], {'weakens': False})

    def test_the_derived_values_have_their_exact_texts(self):
        a = load()
        s = a['sources']
        self.assertEqual(s['ruleset_version'], 'governor-sha256:' + PIN)
        self.assertTrue(s['level_version'].startswith('L1:'))
        self.assertEqual(s['level_version'], 'L1:' + s['policy_version'])
        self.assertEqual(s['level_version'], evaluation_derive.level_version(s['policy_version'])['value'])

    def test_the_policy_sources_are_those_of_the_policy_reader(self):
        a = load()
        parsed = evaluation_policy.read_evaluation_policy(REAL[POLICY])
        self.assertEqual(parsed['result'], 'present')
        for key in ('owner_kept_rules', 'articles', 'default_profiles', 'requirement_profiles', 'delegation', 'auto_accept'):
            self.assertEqual(a['sources'][key], parsed['sources'][key], key)

    def test_the_risk_sources_are_those_of_the_risk_rules_file(self):
        a = load()
        self.assertEqual(a['sources']['risk_rules'], scope_reconcile.rules_from_policy(REAL[RISK]))
        self.assertTrue(a['sources']['risk_rules'])
        for rule in a['sources']['risk_rules']:
            self.assertEqual(set(rule), {'match', 'class'})
            self.assertIn(rule['class'], ('low', 'medium', 'high', 'critical'))
        block = scope_reconcile.policy_block(REAL[RISK])
        versions = [line[len('policy_version: '):] for line in block if line.startswith('policy_version: ')]
        self.assertEqual(len(versions), 1)
        self.assertEqual(a['sources']['policy_version'], versions[0])

    def test_the_provenance(self):
        g, p, e = scenario()
        a = load(g, p, e)
        prov = a['provenance']
        self.assertEqual(len(prov), 6)
        for entry, path in zip(prov[:3], (POLICY, RISK, GOVERNOR)):
            self.assertEqual(set(entry), {'path', 'commit', 'blob', 'sha256'})
            self.assertEqual(entry['path'], path)
            self.assertEqual(entry['commit'], p)
            self.assertEqual(entry['sha256'], hashlib.sha256(REAL[path].encode('utf-8')).hexdigest())
            kind, data = g.objects[entry['blob']]
            self.assertEqual(kind, 'blob')
            self.assertEqual(data, REAL[path].encode('utf-8'))
            self.assertEqual(hashlib.sha256(data).hexdigest(), entry['sha256'])
        self.assertEqual(prov[3], {'pin': 'ci_log', 'value': PIN, 'logs': 1})
        self.assertEqual(prov[4], {'contract': hashlib.sha256(contract_text().encode('utf-8')).hexdigest(), 'commit': e})
        self.assertEqual(prov[5], {'source': 'intent_versions', 'state': 'open gap: the contract names no entity'})

    def test_every_read_is_at_the_policy_ref_and_the_walk_at_the_evaluated_commit(self):
        g, p, e = scenario()
        load(g, p, e)
        for repo, args, timeout in g.calls:
            self.assertEqual(repo, ROOT)
            if args[0] == 'cat-file' and args[1] == '-p' and args[2] in g.objects and g.objects[args[2]][0] == 'commit':
                self.assertIn(args[2], (p, e))
        self.assertTrue(g.commands('diff-tree'))
        self.assertEqual([c[1][-1] for c in g.commands('diff-tree')], [e])
        self.assertEqual(g.commands('diff-tree')[0][1][:-1], evaluation.DIFF_FORM)

    def test_the_call_form_with_no_read_uses_gitread_run_for_the_files_and_for_the_walk(self):
        """read=None: gitread.run is replaced (undone at the end) by the recording stand-in; the files are read with the
        timeout of base_files, the walk reads without one, and every rev-parse names policy_ref exactly."""
        g, p, e = scenario()
        original = gitread.run
        with mock.patch.object(gitread, 'run', g):
            self.assertIs(gitread.run, g)
            a = ES.load_sources(ROOT, p, e, TASK, [GOOD_LOG])
        self.assertIs(gitread.run, original)
        self.assertEqual(a['result'], 'present')
        timed = [c for c in g.calls if c[2] == base_files.TIMEOUT]
        self.assertTrue(timed)
        revs = [c[1][-1] for c in g.commands('rev-parse')]
        self.assertEqual(revs[:4], [p] * 4)  # the look for a project's own rules, then the three files (TASK-402)
        self.assertTrue(revs[4:])
        self.assertEqual(set(revs[4:]), {e})
        self.assertTrue(all(c[2] == base_files.TIMEOUT for c in g.commands('rev-parse')))
        walk = [c for c in g.calls if c[2] is None]
        self.assertTrue(walk)
        self.assertEqual([c[1][-1] for c in g.commands('diff-tree')], [e])
        self.assertTrue(all(c[2] is None for c in g.commands('diff-tree')))
        self.assertEqual(len(timed) + len(walk), len(g.calls))

    def test_every_rev_parse_of_a_load_with_a_read_names_the_policy_ref(self):
        """The rev-parse calls name the policy ref, then the evaluated commit for the contract."""
        g, p, e = scenario()
        load(g, p, e)
        calls = [call[1] for call in g.commands('rev-parse')]
        self.assertEqual(calls[:4], [['rev-parse', '--verify', '--end-of-options', p]] * 4)
        self.assertTrue(calls[4:])
        for call in calls[4:]:
            self.assertEqual(call, ['rev-parse', '--verify', '--end-of-options', e])

    def test_the_task_change_is_the_union_of_the_commits_sorted_without_duplicate(self):
        g = Git()
        base = dict(REAL)
        p = g.commit(g.tree_of(base), message='policy\n')
        c1 = g.commit(g.tree_of(dict(base, a='1', **PATHS3)), (p,), message_of(body='one'))
        c2 = g.commit(g.tree_of(dict(base, a='2', **PATHS3)), (c1,), message_of(body='two'))
        c3 = g.commit(g.tree_of(dict(base, a='3', **dict(PATHS3, **{CONTRACT_PATH: contract_text(), 'docs/a.md': 'x'}))), (c2,), message_of(body='three'))
        g.diffs[c1] = b'tests/b.py\x00src/a.py\x00'
        g.diffs[c2] = b'src/a.py\x00tests/c.py\x00'
        g.diffs[c3] = b'tests/b.py\x00'
        a = load(g, p, c3)
        self.assertEqual(a['changed_paths'], ['src/a.py', 'tests/b.py', 'tests/c.py'])
        self.assertEqual(len(g.commands('diff-tree')), 3)

    def test_the_change_of_a_policy_path_is_passed_on_and_weakens(self):
        a = load(*scenario(changed=(POLICY,)))
        self.assertEqual(a['changed_paths'], [POLICY])
        self.assertEqual(a['sources']['evidence_comparison'], {'weakens': True})

    def test_an_evidence_defining_change_weakens(self):
        a = load(*scenario(changed=(NEW6[0],)))
        self.assertEqual(a['sources']['evidence_comparison'], {'weakens': True})


class AC2TheNextStep(Base):
    def test_eval_inputs_refuses_the_open_gap_and_names_only_it(self):
        """The contract values here are fixture contract values, labelled as not policy (D-7063 N8): the test checks
        that, for the contract of scenario(), which names no entity, the one refusal of the next step is the open gap of
        intent_versions, whatever the values given to eval_inputs say."""
        a = load()
        contract = {'traces_to': ['G1'], 'risk': 'low', 'owner_kept_act': 'false', 'verification_plan': [{'gate': 'G1'}],
                    'autonomy': {}}
        made = eval_inputs.eval_inputs(TASK, 'b' * 40, 'a' * 40, contract, 'c' * 64, a['changed_paths'], [], a['sources'],
                                       [], 'recorder')
        self.assertEqual(made['refusal'], {'reason': 'gap', 'detail': 'open gaps: intent_versions'})


class AC3ThePin(Base):
    def test_the_pin_from_one_log(self):
        self.assertEqual(ES.pinned_governor([GOOD_LOG]), {'value': PIN, 'findings': []})

    def test_the_pin_from_several_logs_of_one_value(self):
        self.assertEqual(ES.pinned_governor([GOOD_LOG, GOOD_LOG, log_of(pin_line(), pin_line())])['value'], PIN)

    def test_a_line_of_another_job_is_skipped(self):
        other = log_of('checks\tSet up\t' + STAMP + ' x', pin_line('f' * 64, job='native'), pin_line())
        self.assertEqual(ES.pinned_governor([other])['value'], PIN)

    def test_a_log_with_no_line_of_the_job_is_refused(self):
        r = ES.pinned_governor([log_of(pin_line(job='native'))])
        self.assertIsNone(r['value'])
        self.assertEqual(r['findings'][0]['reason'], 'pin')

    def test_a_log_with_no_pin_line_is_refused(self):
        r = ES.pinned_governor([log_of('checks\tRun\t' + STAMP + ' nothing here')])
        self.assertIsNone(r['value'])

    def test_differing_pins_are_refused(self):
        r = ES.pinned_governor([GOOD_LOG, log_of(pin_line('0' * 64))])
        self.assertIsNone(r['value'])
        self.assertEqual(r['findings'][0]['reason'], 'pin')
        r = ES.pinned_governor([log_of(pin_line(), pin_line('0' * 64))])
        self.assertIsNone(r['value'])

    def test_the_form_of_the_hash_and_of_the_message(self):
        for line in (pin_line(PIN[:63]), pin_line(PIN + '0'), pin_line(PIN.upper()), pin_line(lead=' '),
                     pin_line(lead='   '), pin_line(lead=''), pin_line(name='AIEOS_PINNED_GOVERNORS'),
                     pin_line(name='aieos_pinned_governor')):
            r = ES.pinned_governor([log_of(line)])
            self.assertIsNone(r['value'], line)

    def test_a_line_not_in_the_log_form_refuses_the_log(self):
        for bad in ('checks\tonly two fields', 'no tabs at all', 'checks\tRun\tnot a stamp message',
                    'checks\tRun\t' + STAMP[:-1]):
            r = ES.pinned_governor([log_of(pin_line(), bad)])
            self.assertIsNone(r['value'], bad)

    def test_a_timestamp_only_line_and_a_bom_are_in_form(self):
        log = log_of('checks\tRun\t' + STAMP, '\ufeff'.join(('checks\tRun\t', STAMP + ' text')), pin_line())
        self.assertEqual(ES.pinned_governor([log])['value'], PIN)

    def test_one_trailing_cr_is_taken_off_a_line_and_two_are_not(self):
        one = pin_line() + '\r\n'
        self.assertEqual(ES.pinned_governor([one])['value'], PIN)
        two = pin_line() + '\r\r\n'
        self.assertIsNone(ES.pinned_governor([two])['value'])

    def test_an_empty_list_an_empty_log_and_a_wrong_type_are_refused(self):
        for bad in ([], [''], ['\n'], None, 'text', [None], [b'x'], (GOOD_LOG,), 5, b'x', 1.5, True, {}, [5], [[GOOD_LOG]]):
            r = ES.pinned_governor(bad)
            self.assertIsNone(r['value'], repr(bad))
            self.assertEqual(r['findings'][0]['reason'], 'pin')

    def test_load_sources_with_an_empty_list_of_logs_passes_the_argument_step_and_is_refused_as_pin(self):
        g, p, e = scenario()
        self.refused(load(g, p, e, ci_logs=[]), 'pin')
        self.assertTrue(g.calls)

    def test_the_tab_in_the_message_is_kept_in_the_third_field(self):
        log = log_of('checks\tRun\t' + STAMP + ' a\tb', pin_line())
        self.assertEqual(ES.pinned_governor([log])['value'], PIN)

    def test_the_reasons_and_the_closed_form(self):
        r = ES.pinned_governor([])
        self.assertEqual(set(r), {'value', 'findings'})
        self.assertEqual(set(r['findings'][0]), {'reason', 'detail'})
        self.assertEqual(ES.pinned_governor([GOOD_LOG])['findings'], [])

    def test_the_governor_hash_differing_from_the_pin_is_refused_by_load_sources(self):
        a = load(ci_logs=[log_of(pin_line('1' * 64))])
        self.assertEqual(reason_of(a), 'governor')
        self.refused(a, 'governor')

    def test_a_missing_pin_is_refused_by_load_sources(self):
        self.refused(load(ci_logs=[log_of('checks\tRun\t' + STAMP + ' none')]), 'pin')


class TASK167TheGivenPin(Base):
    """TASK-167 AC3: a pin given by keyword in place of the CI logs."""

    def test_the_given_pin_gives_the_same_sources_and_names_its_origin(self):
        g, p, e = scenario()
        from_logs = load(g, p, e)
        with mock.patch.object(ES, 'pinned_governor', side_effect=AssertionError('the logs were read')):
            given = load(g, p, e, ci_logs=None, pin=PIN)
        self.assertEqual(given['result'], 'present', given['findings'])
        self.assertEqual(given['sources'], from_logs['sources'])
        self.assertEqual(given['changed_paths'], from_logs['changed_paths'])
        self.assertEqual(given['provenance'][3], {'pin': 'given', 'value': PIN})
        self.assertEqual(from_logs['provenance'][3], {'pin': 'ci_log', 'value': PIN, 'logs': 1})
        self.assertEqual(given['provenance'][:3] + given['provenance'][4:],
                         from_logs['provenance'][:3] + from_logs['provenance'][4:])

    def test_a_pin_out_of_form_or_with_logs_is_an_argument_refusal(self):
        for changes, detail in (({'ci_logs': None, 'pin': 'x'}, 'pin is not 64 lowercase hexadecimal characters'),
                                ({'ci_logs': None, 'pin': PIN.upper()},
                                 'pin is not 64 lowercase hexadecimal characters'),
                                ({'ci_logs': None, 'pin': 5}, 'pin is not 64 lowercase hexadecimal characters'),
                                ({'ci_logs': [GOOD_LOG], 'pin': PIN}, 'ci_logs is given together with a pin'),
                                ({'ci_logs': [], 'pin': PIN}, 'ci_logs is given together with a pin')):
            with self.subTest(changes):
                self.assertEqual(self.refused(load(**changes), 'argument'), detail)

    def test_no_logs_and_no_pin_is_refused_as_before(self):
        self.assertEqual(self.refused(load(ci_logs=None), 'argument'), 'ci_logs is not a list of texts')

    def test_a_governor_that_differs_from_the_given_pin_is_refused(self):
        self.refused(load(ci_logs=None, pin='1' * 64), 'governor')


class AC3ThePartialSavedLogs(Base):
    """AC3 (i): the partial form of the four whole saved logs (the fixture above, made by script)."""

    @staticmethod
    def text_of(lines):
        return '\n'.join(lines) + '\n'

    def test_the_fixture_has_the_pinned_shape(self):
        self.assertEqual(len(PARTIAL_LOGS), 4)
        for name, lines in PARTIAL_LOGS:
            self.assertEqual(len(lines), 29, name)
            self.assertTrue(all(line.startswith('checks\t') for line in lines), name)
            named = [line for line in lines if 'AIEOS_PINNED_GOVERNOR' in line]
            self.assertEqual(len(named), 26, name)
            self.assertEqual(sum(1 for line in named if line.endswith('  AIEOS_PINNED_GOVERNOR: ' + SAVED_PIN)), 22, name)
            self.assertEqual(sum(1 for line in named if '\x1b[' in line), 4, name)
            self.assertTrue(lines[0].split('\t')[2].startswith('\ufeff'), name)

    def test_each_partial_log_gives_the_pin(self):
        for name, lines in PARTIAL_LOGS:
            self.assertEqual(ES.pinned_governor([self.text_of(lines)]), {'value': SAVED_PIN, 'findings': []}, name)

    def test_the_four_together_give_the_pin(self):
        logs = [self.text_of(lines) for _, lines in PARTIAL_LOGS]
        self.assertEqual(ES.pinned_governor(logs), {'value': SAVED_PIN, 'findings': []})

    def test_the_lines_with_the_name_inside_other_text_give_no_pin_alone(self):
        for name, lines in PARTIAL_LOGS:
            only = [line for line in lines if '\x1b[' in line or 'AIEOS_PINNED_GOVERNOR' not in line]
            r = ES.pinned_governor([self.text_of(only)])
            self.assertIsNone(r['value'], name)
            self.assertEqual(r['findings'][0]['reason'], 'pin', name)

    def test_a_partial_log_with_the_echo_lines_of_another_value_is_refused(self):
        name, lines = PARTIAL_LOGS[0]
        other = [line.replace(SAVED_PIN, '3' * 64) if line.endswith(SAVED_PIN) else line for line in lines]
        self.assertIsNone(ES.pinned_governor([self.text_of(lines), self.text_of(other)])['value'])

    def test_a_tab_lead_is_refused(self):
        self.assertIsNone(ES.pinned_governor([log_of(pin_line(lead='\t'))])['value'])
        self.assertIsNone(ES.pinned_governor([log_of(pin_line(lead=' \t'))])['value'])

    def test_the_name_inside_other_text_only_is_refused(self):
        line = 'checks\tRun\t' + STAMP + " PINNED = os.environ.get('AIEOS_PINNED_GOVERNOR', '')"
        r = ES.pinned_governor([log_of(line)])
        self.assertIsNone(r['value'])
        self.assertEqual(r['findings'][0]['reason'], 'pin')
        line = 'checks\tRun\t' + STAMP + ' text   AIEOS_PINNED_GOVERNOR: ' + SAVED_PIN
        self.assertIsNone(ES.pinned_governor([log_of(line)])['value'])

    def test_several_logs_where_one_has_no_pin_line_are_refused(self):
        none = log_of('checks\tRun\t' + STAMP + ' nothing')
        for logs in ([GOOD_LOG, none], [none, GOOD_LOG], [GOOD_LOG, GOOD_LOG, none]):
            self.assertIsNone(ES.pinned_governor(logs)['value'])

    def test_a_very_long_text_is_refused_without_a_raise(self):
        long_line = 'checks\tRun\t' + STAMP + ' ' + 'x' * 2000000
        r = ES.pinned_governor([log_of(long_line)])
        self.assertIsNone(r['value'])
        self.assertEqual(r['findings'][0]['reason'], 'pin')
        self.assertLessEqual(len(r['findings'][0]['detail']), 200)
        r = ES.pinned_governor([log_of(pin_line(), long_line)])
        self.assertEqual(r['value'], PIN)


class AC4ParseJson(unittest.TestCase):
    def test_plain_values(self):
        for text, value in (('null', None), ('true', True), ('0', 0), ('-1.5', -1.5), ('"s"', 's'), ('[]', []),
                            ('{}', {}), ('{"a": [1, {"b": null}]}', {'a': [1, {'b': None}]})):
            self.assertEqual(ES.parse_json(text), {'value': value, 'findings': []}, text)

    def test_valid_nested_data_equals_json_loads_of_the_same_text(self):
        for text in ('{"a": [1, 2.5, {"b": [true, false, null, "x"]}], "c": {"d": {"e": []}}}', '[[[1], [2, [3]]], {"k": "v"}]',
                     '{"s": "\\u00e9\\n", "n": -0, "m": 1e2}', ' \n[1, 2]\t', '"text"', '12345678901234567890'):
            self.assertEqual(ES.parse_json(text), {'value': json.loads(text), 'findings': []}, text)

    def test_null_gives_none_with_no_finding(self):
        r = ES.parse_json('null')
        self.assertIsNone(r['value'])
        self.assertEqual(r['findings'], [])

    def test_the_constants_are_refused_at_any_depth(self):
        for text in ('NaN', 'Infinity', '-Infinity', '[NaN]', '{"a": [[Infinity]]}', '{"a": {"b": -Infinity}}'):
            r = ES.parse_json(text)
            self.assertIsNone(r['value'], text)
            self.assertEqual(r['findings'][0]['reason'], 'constant', text)

    def test_a_repeated_key_is_refused_at_any_depth(self):
        for text in ('{"a": 1, "a": 2}', '[{"a": 1, "b": 2, "a": 3}]', '{"x": {"y": 1, "y": 1}}'):
            r = ES.parse_json(text)
            self.assertIsNone(r['value'], text)
            self.assertEqual(r['findings'][0]['reason'], 'duplicate', text)

    def test_the_same_key_in_two_objects_is_not_a_repeat(self):
        self.assertEqual(ES.parse_json('[{"a": 1}, {"a": 2}]')['value'], [{'a': 1}, {'a': 2}])

    def test_depth_fifty_is_taken_and_fifty_one_refused(self):
        self.assertEqual(ES.parse_json('[' * 50 + ']' * 50)['findings'], [])
        r = ES.parse_json('[' * 51 + ']' * 51)
        self.assertIsNone(r['value'])
        self.assertEqual(r['findings'][0]['reason'], 'plain')

    def test_a_float_that_is_not_finite_is_refused_as_not_plain(self):
        r = ES.parse_json('1e400')
        self.assertIsNone(r['value'])
        self.assertEqual(r['findings'][0]['reason'], 'plain')

    def test_text_that_is_not_json_or_too_deep_for_the_parser(self):
        for text in ('{', '[1,]', "{'a': 1}", 'tru', '1 2'):
            r = ES.parse_json(text)
            self.assertIsNone(r['value'], text)
            self.assertEqual(r['findings'][0]['reason'], 'json', text)
        r = ES.parse_json('[' * 100000 + ']' * 100000)
        self.assertIsNone(r['value'])
        self.assertEqual(r['findings'][0]['reason'], 'json')

    def test_an_integer_literal_over_the_interpreter_limit_is_refused_as_json(self):
        """The limit of digits is the interpreter's own (sys.get_int_max_str_digits); the run states its Python."""
        if not hasattr(sys, 'get_int_max_str_digits'):
            self.skipTest('this interpreter has no limit of digits for an integer text (Python %s)' % sys.version.split()[0])
        limit = sys.get_int_max_str_digits()
        if limit == 0:
            self.skipTest('this interpreter has no limit of digits for an integer text (Python %s)' % sys.version.split()[0])
        r = ES.parse_json('1' * (limit + 1))
        self.assertIsNone(r['value'])
        self.assertEqual(r['findings'][0]['reason'], 'json')
        self.assertEqual(ES.parse_json('1' * limit)['findings'], [])

    def test_the_finding_of_plain_data_is_passed_on_with_its_detail_unchanged(self):
        r = ES.parse_json('1e400')
        self.assertEqual(r['findings'][0]['detail'], evaluation_derive.plain_data_problem(float('inf'))['detail'])
        deep = []
        for _ in range(50):
            deep = [deep]
        self.assertEqual(ES.parse_json('[' * 51 + ']' * 51)['findings'][0]['detail'],
                         evaluation_derive.plain_data_problem(deep)['detail'])

    def test_an_argument_that_is_not_a_text_is_refused(self):
        for bad in (None, b'{}', 1, [], {}, '\ud800', ''):
            r = ES.parse_json(bad)
            self.assertIsNone(r['value'], repr(bad))
            self.assertEqual(r['findings'][0]['reason'], 'argument', repr(bad))

    def test_the_reasons_are_a_closed_set(self):
        seen = set()
        for text in ('NaN', '{"a":1,"a":2}', '{', '1e400', '[' * 51 + ']' * 51):
            seen.add(ES.parse_json(text)['findings'][0]['reason'])
        seen.add(ES.parse_json(None)['findings'][0]['reason'])
        self.assertEqual(seen, {'argument', 'json', 'constant', 'duplicate', 'plain'})

    def test_a_lone_surrogate_in_a_key_or_a_string_is_refused_as_not_plain(self):
        for text in ('"\\ud800"', '{"\\ud800": 1}', '{"a": [1, {"b": "x\\udfff"}]}', '[["\\ud800"]]'):
            r = ES.parse_json(text)
            self.assertIsNone(r['value'], text)
            self.assertEqual(len(r['findings']), 1)
            self.assertEqual(r['findings'][0]['reason'], 'plain', text)

    def test_a_paired_surrogate_escape_is_one_character_and_is_taken(self):
        r = ES.parse_json('{"\\ud83d\\ude00": "\\ud83d\\ude00"}')
        self.assertEqual(r['findings'], [])
        self.assertEqual(r['value'], {'\U0001F600': '\U0001F600'})

    def test_a_str_subclass_does_not_matter_for_the_form(self):
        class S(str):
            pass
        self.assertEqual(ES.parse_json(S('[1]'))['findings'][0]['reason'], 'argument')

    def test_the_value_is_a_fresh_one_each_call(self):
        a = ES.parse_json('{"a": [1]}')['value']
        b = ES.parse_json('{"a": [1]}')['value']
        self.assertEqual(a, b)
        self.assertIsNot(a, b)
        self.assertIsNot(a['a'], b['a'])


class AC5TheChangedPaths(Base):
    def test_one_commit(self):
        self.assertEqual(load(*scenario(changed=('src/b.py', 'src/a.py')))['changed_paths'], ['src/a.py', 'src/b.py'])

    def test_three_commits_walk_to_the_first_one_that_is_not_the_tasks(self):
        g, p, e = scenario(parents=3)
        a = load(g, p, e)
        self.assertEqual(a['result'], 'present')
        self.assertEqual(len(g.commands('diff-tree')), 3)

    def test_a_merge_is_refused_as_git(self):
        g = Git()
        p = g.commit(g.tree_of(dict(REAL)), message='policy\n')
        other = g.commit(g.tree_of(dict(REAL, z='1')), (p,), message='side\n')
        merge = g.commit(g.tree_of(dict(REAL, z='2')), (p, other), message_of())
        g.diffs[merge] = b'src/x.py\x00'
        detail = self.refused(load(g, p, merge), 'git')
        self.assertTrue(detail.startswith('merge:'), detail)

    def test_the_bound_and_exactly_the_bound(self):
        g, p, e = scenario(parents=3)
        self.assertEqual(load(g, p, e, max_commits=3)['result'], 'present')
        detail = self.refused(load(g, p, e, max_commits=2), 'git')
        self.assertTrue(detail.startswith('bound:'), detail)

    def test_a_read_that_raises_is_refused_as_git(self):
        g, p, e = scenario()
        g.override[tuple(evaluation.DIFF_FORM + [e])] = RuntimeError('boom')
        detail = self.refused(load(g, p, e), 'git')
        self.assertEqual(detail, 'git: RuntimeError')

    def test_a_failed_diff_is_refused_as_git(self):
        g, p, e = scenario()
        g.override[tuple(evaluation.DIFF_FORM + [e])] = failed(1)
        self.refused(load(g, p, e), 'git')

    def test_a_change_of_no_path_is_refused_as_git(self):
        self.refused(load(*scenario(changed=())), 'git')

    def test_an_evaluated_commit_that_is_not_the_tasks_is_refused_as_git(self):
        g, p, e = scenario()
        self.refused(load(g, p, e, task_id='TASK-999'), 'git')

    def test_the_private_names_of_evaluation_exist(self):
        defined = {node.name for node in ast.parse((HERE.parents[2] / 'src' / 'aieos_bootstrap' / 'evaluation.py')
                                                   .read_bytes().decode('utf-8')).body
                   if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
        for name in ('_task_commits', '_changed_paths', '_Stop'):
            self.assertIn(name, defined)
            self.assertTrue(hasattr(evaluation, name), name)
        self.assertTrue(issubclass(evaluation._Stop, Exception))


class AC6TheRefusals(Base):
    def test_the_arguments(self):
        g, p, e = scenario()
        for key, bad in (('policy_ref', 'A' * 40), ('policy_ref', 'a' * 39), ('policy_ref', None), ('evaluated_commit', 'b' * 41),
                         ('evaluated_commit', 7), ('task_id', 'TASK-'), ('task_id', 'task-1'), ('task_id', None),
                         ('ci_logs', 'text'), ('ci_logs', (GOOD_LOG,)), ('ci_logs', [None]), ('read', 5),
                         ('max_commits', 0), ('max_commits', 10001), ('max_commits', True), ('max_commits', '3'),
                         ('max_commits', 1.0), ('repo', 'relative'), ('repo', ROOT + '/no/such/folder'), ('repo', None)):
            self.refused(load(g, p, e, **{key: bad}), 'argument')
        self.refused(load(g, p, p), 'argument')

    def test_the_argument_limits_are_taken(self):
        g, p, e = scenario()
        for n in (1, 10000):
            self.assertEqual(load(g, p, e, max_commits=n)['result'], 'present')

    def test_no_read_is_made_for_an_argument_refusal(self):
        g, p, e = scenario()
        self.refused(load(g, p, e, task_id='x'), 'argument')
        self.assertEqual(g.calls, [])

    def test_a_missing_file_a_failed_read_and_a_raising_read_are_one_reason(self):
        for path in (POLICY, RISK, GOVERNOR):
            files = dict(REAL)
            del files[path]
            self.refused(load(*scenario(files)), 'read')
        g, p, e = scenario()
        g.override[('cat-file', '-t', p)] = failed(1)
        self.refused(load(g, p, e), 'read')
        g, p, e = scenario()
        g.override[('cat-file', '-t', p)] = OSError('x')
        self.refused(load(g, p, e), 'read')

    def test_a_file_that_is_not_utf8_is_refused_as_read(self):
        for path in (POLICY, RISK, GOVERNOR):
            files = dict(REAL)
            files[path] = b'\xff\xfe\x00'
            self.refused(load(*scenario(files)), 'read')

    def test_a_policy_that_is_refused_by_the_reader(self):
        files = dict(REAL, **{POLICY: 'no block here\n'})
        detail = self.refused(load(*scenario(files)), 'policy')
        self.assertTrue(detail.startswith('policy: '), detail)
        finding = evaluation_policy.read_evaluation_policy(files[POLICY])['findings'][0]
        self.assertEqual(detail, 'policy: %s line %s' % (finding['reason'], 'none' if finding['line'] is None else finding['line']))

    def test_the_policy_detail_is_exactly_reason_and_line_for_several_texts(self):
        numbered = 0
        text = REAL[POLICY]
        for broken in ('no block here\n', text + '\na line after the last key\n', text.replace('articles:', 'articles :', 1),
                       text.replace('\n', '\n\n', 3), text[:len(text) // 2],
                       text.replace('\narticles:', '\njunk line here\narticles:', 1),
                       text.replace('\ndelegation:', '\njunk line here\ndelegation:', 1),
                       text.replace('\nauto_accept:', '\njunk line here\nauto_accept:', 1)):
            parsed = evaluation_policy.read_evaluation_policy(broken)
            if parsed['result'] == 'present':
                continue
            finding = parsed['findings'][0]
            numbered += finding['line'] is not None
            detail = self.refused(load(*scenario(dict(REAL, **{POLICY: broken}))), 'policy')
            self.assertEqual(detail, 'policy: %s line %s' % (finding['reason'], 'none' if finding['line'] is None else finding['line']))
        self.assertGreaterEqual(numbered, 1)

    def test_the_policy_detail_says_line_none_when_the_finding_has_no_line(self):
        made = {'result': 'refused', 'sources': {}, 'findings': [{'reason': 'made', 'line': None, 'detail': 'd'}]}
        with mock.patch.object(evaluation_policy, 'read_evaluation_policy', return_value=made):
            detail = self.refused(load(), 'policy')
        self.assertEqual(detail, 'policy: made line none')
        made = {'result': 'refused', 'sources': {}, 'findings': [{'reason': 'made', 'line': 7, 'detail': 'd'}]}
        with mock.patch.object(evaluation_policy, 'read_evaluation_policy', return_value=made):
            self.assertEqual(self.refused(load(), 'policy'), 'policy: made line 7')

    def test_the_read_detail_is_the_first_finding_of_base_files_unchanged(self):
        for path in (POLICY, RISK, GOVERNOR):
            files = dict(REAL)
            del files[path]
            g, p, e = scenario(files)
            expected = base_files.read_file(ROOT, p, path, g)[1][0]
            self.assertTrue(expected.endswith(' is missing'), expected)
            self.assertEqual(self.refused(load(g, p, e), 'read'), expected)

    def test_the_risk_file_out_of_form(self):
        text = REAL[RISK]
        block = scope_reconcile.policy_block(text)
        version = [line for line in block if line.startswith('policy_version: ')][0]
        for name, files, detail in (
                ('no block', dict(REAL, **{RISK: 'nothing\n'}), 'the risk-rules file has no section 3 block'),
                ('no version', dict(REAL, **{RISK: text.replace(version, '')}),
                 'the block has 0 policy_version lines, not one'),
                ('two versions', dict(REAL, **{RISK: text.replace(version, version + '\n' + version)}),
                 'the block has 2 policy_version lines, not one'),
        ):
            self.assertEqual(self.refused(load(*scenario(files)), 'rules'), detail, name)

    def test_a_rule_out_of_form_and_an_empty_list_refuse_the_whole_read(self):
        text = REAL[RISK]
        block = scope_reconcile.policy_block(text)
        entry = [line for line in block if line.startswith('    risk: ')][0]
        bad = text.replace(entry, '    risk: unknown', 1)
        self.assertEqual(self.refused(load(*scenario(dict(REAL, **{RISK: bad}))), 'rules'), 'risk rule 1 is refused')
        marker = [line for line in block if line.startswith('risk_rules:')][0]
        empty = text[:text.index(marker)] + marker + '\n'
        rest = text[text.index(marker) + len(marker):]
        stop = rest.find('\n```')
        empty += rest[stop + 1:] if stop >= 0 else ''
        self.assertEqual(scope_reconcile.rules_from_policy(empty), [])
        self.assertEqual(self.refused(load(*scenario(dict(REAL, **{RISK: empty}))), 'rules'),
                         'the risk rules are an empty list')

    def test_the_order_of_the_checks(self):
        files = dict(REAL, **{POLICY: 'no block here\n'})
        g, p, e = scenario(files)
        a = load(g, p, e, ci_logs=[log_of(pin_line('2' * 64))])
        self.assertEqual(reason_of(a), 'policy')
        a = load(*scenario(dict(REAL, **{RISK: 'nothing\n'})), ci_logs=[log_of('checks\tRun\t' + STAMP + ' none')])
        self.assertEqual(reason_of(a), 'rules')
        a = load(ci_logs=[log_of('checks\tRun\t' + STAMP + ' none')])
        self.assertEqual(reason_of(a), 'pin')
        g, p, e = scenario()
        self.assertEqual(reason_of(load(g, p, e, task_id='TASK-999', ci_logs=[log_of(pin_line('2' * 64))])), 'governor')
        self.assertEqual(reason_of(load(g, p, e, task_id='TASK-999')), 'git')

    def test_a_missing_file_is_found_before_a_later_fault(self):
        files = dict(REAL)
        del files[RISK]
        a = load(*scenario(files), ci_logs=[''])
        self.assertEqual(reason_of(a), 'read')
        g, p, e = scenario()
        self.assertEqual(reason_of(load(g, p, e, max_commits=0)), 'argument')

    def test_a_keyboard_interrupt_passes_and_a_read_that_gives_nothing_is_refused_as_read(self):
        class Bad:
            def __call__(self, repo, args, timeout=30):
                raise KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            ES.load_sources(ROOT, 'a' * 40, 'b' * 40, TASK, [GOOD_LOG], read=Bad())
        calls = []

        def odd(repo, args, timeout=30):
            calls.append(1)
            return None
        a = ES.load_sources(ROOT, 'a' * 40, 'b' * 40, TASK, [GOOD_LOG], read=odd)
        self.refused(a, 'read')

    def test_the_refusal_is_never_partial(self):
        a = load(ci_logs=[log_of(pin_line('1' * 64))])
        self.assertEqual(set(a), {'result', 'sources', 'changed_paths', 'provenance', 'findings'})
        self.assertIsNone(a['sources'])
        self.assertEqual(a['provenance'], [])

    def test_the_reasons_are_the_closed_set(self):
        allowed = {'argument', 'read', 'policy', 'rules', 'pin', 'governor', 'git', 'contract', 'intent', 'plain'}
        g, p, e = scenario()
        seen = set()
        for kw in ({'task_id': 'x'}, {'ci_logs': [log_of(pin_line('1' * 64))]}, {'ci_logs': ['']}, {'max_commits': 1}):
            r = load(g, p, e, **kw)
            if r['result'] == 'refused':
                seen.add(reason_of(r))
        for case in (scenario(contract=None), scenario(contract=contract_text('input_state: null\n'))):
            seen.add(reason_of(load(*case)))
        self.assertLessEqual({'contract', 'intent'}, seen)
        self.assertLessEqual(seen, allowed)
        self.assertEqual(ES.pinned_governor([])['findings'][0]['reason'], 'pin')

    def test_the_detail_is_cut(self):
        g, p, e = scenario()
        long = ('abcdefghij' * 50)
        made = {'value': None, 'findings': [{'reason': 'pin', 'detail': long}]}
        with mock.patch.object(evaluation_derive, 'ruleset_version', return_value=made) as stand_in:
            d = self.refused(load(g, p, e), 'governor')
        self.assertEqual(stand_in.call_count, 1)
        self.assertEqual(len(long), 500)
        self.assertEqual(len(d), 200)
        self.assertEqual(d, long[:200])

    def test_the_helper_refusals_have_a_cut_detail(self):
        r = ES._Refuse('git', 'x' * 500)
        self.assertEqual(len(r.detail), 200)
        self.assertFalse(isinstance(r, ValueError))
        self.assertFalse(isinstance(ES._Reject('json'), ValueError))

    def test_a_finding_passed_on_from_the_walk_names_the_commit_first_and_is_cut(self):
        """DEF-0239 (2): a re-prefixed _belongs finding passed on by the walk (built here, _task_commits mocked)
        is cut at 200 characters; its first 54 are 'git: commit <id>: ', so less of its own text is kept."""
        commit = 'ab' * 20
        finding = 'git: commit %s: %s' % (commit, 'x' * 500)
        stop = evaluation._Stop('git', [finding])
        with mock.patch.object(evaluation, '_task_commits', side_effect=stop):
            with self.assertRaises(ES._Refuse) as caught:
                ES._walk('repo', 'TASK-1', commit, None, 1000)
        self.assertEqual(caught.exception.reason, 'git')
        self.assertEqual(len(caught.exception.detail), 200)
        self.assertEqual(caught.exception.detail, finding[:200])
        self.assertTrue(caught.exception.detail.startswith('git: commit %s: ' % commit))


class AC6TheGenericPathAndTheRows(Base):
    GOOD = {'match': ['src/**'], 'class': 'low'}

    def test_a_helper_replaced_by_one_that_raises_gives_the_generic_detail_exactly(self):
        for name, error in (('_risk_sources', LookupError), ('_walk', ZeroDivisionError), ('_read', KeyError)):
            with mock.patch.object(ES, name, side_effect=error('a text that must not be in the detail')):
                a = load()
            self.assertEqual(self.refused(a, 'argument'), 'an unexpected error: ' + error.__name__)
        self.assertEqual(load()['result'], 'present')

    def test_a_replaced_helper_is_undone_at_the_end(self):
        original = ES._risk_sources
        with mock.patch.object(ES, '_risk_sources', side_effect=LookupError):
            self.assertIsNot(ES._risk_sources, original)
        self.assertIs(ES._risk_sources, original)

    def test_a_keyboard_interrupt_from_a_read_passes_through(self):
        def stop(repo, args, timeout=None):
            raise KeyboardInterrupt
        g, p, e = scenario()
        with self.assertRaises(KeyboardInterrupt):
            ES.load_sources(ROOT, p, e, TASK, [GOOD_LOG], read=stop)

    def test_no_input_is_changed(self):
        g, p, e = scenario(parents=2)
        logs = [GOOD_LOG, log_of(pin_line())]
        logs_before = list(logs)
        objects_before = dict(g.objects)
        diffs_before = dict(g.diffs)
        a = load(g, p, e, ci_logs=logs)
        self.assertEqual(a['result'], 'present')
        self.assertEqual(logs, logs_before)
        self.assertEqual(g.objects, objects_before)
        self.assertEqual(g.diffs, diffs_before)
        before = json.dumps(a, sort_keys=True)
        load(g, p, e, ci_logs=logs)
        self.assertEqual(json.dumps(a, sort_keys=True), before)

    def test_two_faults_the_first_in_the_order_wins(self):
        broken = dict(REAL, **{POLICY: 'no block here\n'})
        files = dict(broken)
        del files[GOVERNOR]
        self.assertEqual(reason_of(load(*scenario(files))), 'read')
        files = dict(broken)
        del files[RISK]
        self.assertEqual(reason_of(load(*scenario(files))), 'read')
        g, p, e = scenario()
        self.assertEqual(reason_of(load(g, p, e, task_id='TASK-999', ci_logs=[''])), 'pin')
        self.assertEqual(reason_of(load(g, p, e, task_id='TASK-999', ci_logs=[log_of(pin_line(PIN[:60]))])), 'pin')
        self.assertEqual(reason_of(load(g, p, e, task_id='TASK-999', ci_logs=[log_of(pin_line('4' * 64))])), 'governor')

    def refused_rule_row(self, rules, index):
        with mock.patch.object(scope_reconcile, 'rules_from_policy', return_value=rules):
            a = load()
        self.assertEqual(self.refused(a, 'rules'), 'risk rule %d is refused' % index)

    def test_one_row_per_condition_of_a_rule_out_of_form(self):
        good = self.GOOD
        for rule in ({'match': ['a'], 'class': 'low', 'extra': 1}, {'match': ['a']}, {'class': 'low'},
                     {'match': ['a'], 'class': 'urgent'}, {'match': ['a'], 'class': None}, {'match': 'a', 'class': 'low'},
                     {'match': ('a',), 'class': 'low'}, {'match': [], 'class': 'low'}, {'match': [1], 'class': 'low'},
                     {'match': ['a', None], 'class': 'low'}, ['a'], None, 'x', scope_reconcile.REFUSED_RULE):
            self.refused_rule_row([rule], 1)
            self.refused_rule_row([good, rule], 2)

    def test_a_rule_list_that_is_empty_or_not_a_list_is_refused_as_rules(self):
        for rules in ([], None, ()):
            with mock.patch.object(scope_reconcile, 'rules_from_policy', return_value=rules):
                self.refused(load(), 'rules')

    def test_good_rules_are_passed_on_as_given_by_the_producer(self):
        with mock.patch.object(scope_reconcile, 'rules_from_policy', return_value=[self.GOOD, {'match': ['a', 'b'], 'class': 'high'}]):
            a = load()
        self.assertEqual(a['sources']['risk_rules'], [self.GOOD, {'match': ['a', 'b'], 'class': 'high'}])

    def test_the_details_of_the_findings_are_passed_on_unchanged(self):
        bad = hashlib.sha256(b'x').hexdigest()
        a = load(ci_logs=[log_of(pin_line(bad))])
        expected = evaluation_derive.ruleset_version(REAL[GOVERNOR].encode('utf-8'), bad)['findings'][0]['detail']
        self.assertEqual(self.refused(a, 'governor'), expected)
        with mock.patch.object(evaluation_derive, 'plain_data_problem', return_value={'reason': 'type', 'detail': 'a made-up detail'}):
            a = load()
        self.assertEqual(self.refused(a, 'plain'), 'a made-up detail')

    def test_the_helpers_of_evaluation_with_the_same_stand_in_give_the_same_list(self):
        g, p, e = scenario(parents=3)
        commits = evaluation._task_commits(g, ROOT, TASK, e, 1000)
        self.assertEqual(len(commits), 3)
        self.assertEqual(evaluation._changed_paths(g, ROOT, commits), load(g, p, e)['changed_paths'])


class AC6TheCheckOfEveryAnswer(Base):
    """AC6: the answer of every call, present or refused, is checked once with plain_data_problem before it is given."""

    def checked_once(self, call):
        real = evaluation_derive.plain_data_problem
        with mock.patch.object(evaluation_derive, 'plain_data_problem', wraps=real) as check:
            answer = call()
        self.assertIs(evaluation_derive.plain_data_problem, real)
        self.assertEqual(check.call_count, 1)
        self.assertIs(check.call_args.args[0], answer)
        return answer

    def refused_calls(self):
        files = dict(REAL)
        del files[RISK]
        g, p, e = scenario()
        return (('argument', lambda: load(g, p, e, task_id='x')), ('read', lambda: load(*scenario(files))),
                ('git', lambda: load(g, p, e, task_id='TASK-999')), ('pin', lambda: load(g, p, e, ci_logs=[])))

    def test_a_present_answer_is_checked_once(self):
        self.assertEqual(self.checked_once(load)['result'], 'present')

    def test_each_refused_answer_is_checked_once(self):
        for reason, call in self.refused_calls():
            self.refused(self.checked_once(call), reason)

    def test_the_generic_refusal_of_an_unexpected_error_is_checked_once(self):
        with mock.patch.object(ES, '_risk_sources', side_effect=LookupError):
            answer = self.checked_once(load)
        self.assertEqual(self.refused(answer, 'argument'), 'an unexpected error: LookupError')

    def test_a_finding_on_a_refused_answer_gives_a_refusal_with_the_reason_plain(self):
        found = {'reason': 'type', 'detail': 'a made-up detail'}
        for reason, call in self.refused_calls():
            with mock.patch.object(evaluation_derive, 'plain_data_problem', return_value=found) as check:
                answer = call()
            self.assertEqual(self.refused(answer, 'plain'), 'a made-up detail', reason)
            self.assertEqual(check.call_count, 1, reason)

    def test_an_error_inside_the_check_gives_the_generic_refusal_and_no_raise(self):
        calls = [('present', load)] + list(self.refused_calls())
        for name, call in calls:
            with mock.patch.object(evaluation_derive, 'plain_data_problem', side_effect=RuntimeError('a text')):
                answer = call()
            self.assertEqual(self.refused(answer, 'argument'), 'an unexpected error: RuntimeError', name)


class AC6F1NoSharedContainer(Base):
    def test_no_container_of_the_answer_occurs_twice_by_identity(self):
        a = load()
        seen = {}
        stack = [a]
        while stack:
            item = stack.pop()
            if type(item) in (dict, list):
                self.assertNotIn(id(item), seen)
                seen[id(item)] = item
                stack.extend(item.values() if type(item) is dict else item)

    def test_two_calls_share_no_container(self):
        g, p, e = scenario()
        a, b = load(g, p, e), load(g, p, e)
        self.assertEqual(a, b)
        self.assertIsNot(a['sources']['risk_rules'], b['sources']['risk_rules'])
        self.assertIsNot(a['sources']['articles'], b['sources']['articles'])
        self.assertIsNot(a['changed_paths'], b['changed_paths'])

    def test_the_answer_is_plain_data(self):
        self.assertIsNone(evaluation_derive.plain_data_problem(load()))
        self.assertEqual(json.loads(json.dumps(load())), load())


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def dm_row(path, text, revision=3):
    return '| A1 | `%s` revision %d (%s), a row |' % (path, revision, sha(text))


def entities_state(entities):
    lines = ''.join('    %s: %s\n' % (k, v) for k, v in entities.items())
    return 'input_state:\n  intent_versions:\n' + lines


def intent_scenario(traced=None, dm=None, state=None, changed=('src/x.py',), evaluated=None):
    """A policy commit holding the three files, the decision matrix and the traced files, and a task commit whose contract
    names them; traced is path -> text, dm the matrix text (rows of all traced files when None), state the input_state
    block (the traced entities when None), evaluated extra files of the task commit."""
    traced = {'docs/a.md': 'alpha\n', 'docs/b.md': 'beta\n'} if traced is None else traced
    if dm is None:
        dm = '# DM\n\n' + ''.join(dm_row(k, v) + '\n' for k, v in traced.items())
    if state is None:
        state = entities_state({k: sha(v) for k, v in traced.items()})
    g = Git()
    base = dict(REAL, **traced)
    base[ES.DM_PATH] = dm
    p = g.commit(g.tree_of(base), message='policy\n')
    files = dict(dict.fromkeys(changed + ('docs/a.md',), 'x'), **dict(base, **{CONTRACT_PATH: contract_text(state)}))
    files.update(evaluated or {})
    e = g.commit(g.tree_of(files), parents=(p,), message=message_of())
    g.diffs[e] = b''.join(name.encode('utf-8') + b'\x00' for name in changed)
    return g, p, e


REQ_PATH = '.aieos/intent/requirements/REQ-1.md'
REQ_FILE = '---\nid: REQ-1\nversion: v2\ntitle: T\n---\n'


class TASK357TheIdKeys(Base):
    """TASK-357 AC3: an id key is read at the policy ref; a traced ADR id is refused."""

    def test_an_id_key_alone_reads_no_matrix(self):
        g, p, e = intent_scenario(traced={REQ_PATH: REQ_FILE}, dm='no rows\n', state=entities_state({'REQ-1': 'v2'}))
        a = load(g, p, e)
        self.assertEqual(a['result'], 'present', a['findings'])
        self.assertEqual(a['sources']['intent_versions'], {'REQ-1': 'v2'})
        read = [x.get('path') for x in a['provenance']]
        self.assertIn(REQ_PATH, read)
        self.assertNotIn(ES.DM_PATH, read)

    def test_an_id_key_and_a_path_key_together(self):
        g, p, e = intent_scenario(traced={REQ_PATH: REQ_FILE, 'docs/a.md': 'alpha\n'},
                                  dm=dm_row('docs/a.md', 'alpha\n') + '\n',
                                  state=entities_state({'REQ-1': 'v2', 'docs/a.md': sha('alpha\n')}))
        a = load(g, p, e)
        self.assertEqual(a['sources']['intent_versions'], {'REQ-1': 'v2', 'docs/a.md': 'v3'}, a['findings'])

    def test_another_version_an_absent_and_a_refused_file_are_refused(self):
        for traced, key, word in (({REQ_PATH: REQ_FILE}, {'REQ-1': 'v1'}, 'stale: the version at policy_ref'),
                                  ({}, {'REQ-1': 'v2'}, 'is missing'),
                                  ({REQ_PATH: 'x\n'}, {'REQ-1': 'v2'}, 'no front-matter block')):
            g, p, e = intent_scenario(traced=traced, dm='no rows\n', state=entities_state(key))
            a = self.refused(load(g, p, e), 'intent')
            self.assertIn(word, a)

    def test_a_specification_key_needs_the_requirements_it_names(self):
        spec = '---\nid: SPEC-1\nversion: v1\ntitle: S\ntraces_to: [REQ-1]\n---\n'
        key = '.aieos/intent/specs/SPEC-1.md'
        g, p, e = intent_scenario(traced={key: spec, REQ_PATH: REQ_FILE}, dm='no rows\n',
                                  state=entities_state({'REQ-1': 'v2', 'SPEC-1': 'v1'}))
        a = load(g, p, e)
        self.assertEqual(a['sources']['intent_versions'], {'REQ-1': 'v2', 'SPEC-1': 'v1'}, a['findings'])
        self.assertEqual([x['path'] for x in a['provenance'] if x.get('path') in (key, REQ_PATH)], [REQ_PATH, key])
        for traced in ({key: spec}, {key: spec, REQ_PATH: 'x\n'}):
            g, p, e = intent_scenario(traced=traced, dm='no rows\n', state=entities_state({'SPEC-1': 'v1'}))
            self.assertIn('a requirement it names', self.refused(load(g, p, e), 'intent'))

    def test_an_id_key_and_its_requirements_are_read_at_the_policy_ref(self):
        spec = '---\nid: SPEC-1\nversion: v1\ntitle: S\ntraces_to: [REQ-1]\n---\n'
        key = '.aieos/intent/specs/SPEC-1.md'
        g, p, e = intent_scenario(traced={key: spec, REQ_PATH: REQ_FILE}, dm='no rows\n',
                                  state=entities_state({'SPEC-1': 'v1'}),
                                  evaluated={key: spec.replace('v1', 'v9'), REQ_PATH: 'x\n'})
        a = load(g, p, e)
        self.assertEqual(a['sources']['intent_versions'], {'SPEC-1': 'v1'}, a['findings'])
        self.assertEqual([(x['path'], x['commit']) for x in a['provenance'] if x.get('path') in (key, REQ_PATH)],
                         [(key, p), (REQ_PATH, p)])

    def test_a_traced_adr_id_is_refused_with_or_without_intent_versions(self):
        for entry in ('ADR-1',):
            for state in ('', entities_state({'docs/a.md': sha('alpha\n')})):
                text = contract_text(state).replace('  - docs/a.md\n', '  - docs/a.md\n  - %s\n' % entry)
                g, p, e = scenario(contract=text)
                a = self.refused(load(g, p, e), 'intent')
                self.assertIn('traces_to holds the ADR id ' + entry, a)


class AC3TheIntentStep(Base):
    """TASK-160 AC3: the contract at the evaluated commit, the decision matrix and the traced files at the policy ref."""

    def test_the_mapped_answer_with_its_provenance_and_reads(self):
        g, p, e = intent_scenario()
        a = load(g, p, e)
        self.assertEqual(a['result'], 'present', a['findings'])
        self.assertEqual(a['sources']['intent_versions'], {'docs/a.md': 'v3', 'docs/b.md': 'v3'})
        self.assertEqual(list(a['sources']), list(KEYS))
        prov = a['provenance']
        self.assertEqual(len(prov), 9)
        self.assertEqual(prov[3]['pin'], 'ci_log')
        state = entities_state({'docs/a.md': sha('alpha\n'), 'docs/b.md': sha('beta\n')})
        self.assertEqual(prov[4], {'contract': sha(contract_text(state)), 'commit': e})
        for entry, path in zip(prov[5:8], (ES.DM_PATH, 'docs/a.md', 'docs/b.md')):
            self.assertEqual(set(entry), {'path', 'commit', 'blob', 'sha256'})
            self.assertEqual((entry['path'], entry['commit']), (path, p))
            self.assertEqual(hashlib.sha256(g.objects[entry['blob']][1]).hexdigest(), entry['sha256'])
            self.assertIn(['cat-file', '-p', entry['blob']], [c[1] for c in g.calls])
        self.assertEqual(prov[8], {'source': 'intent_versions', 'state': 'mapped',
                                   'versions': {'docs/a.md': 'v3', 'docs/b.md': 'v3'}})
        self.assertIsNot(prov[8]['versions'], a['sources']['intent_versions'])
        seen, stack = set(), [a]
        while stack:
            item = stack.pop()
            if type(item) in (dict, list):
                self.assertNotIn(id(item), seen)
                seen.add(id(item))
                stack.extend(item.values() if type(item) is dict else item)
        revs = [c[1][-1] for c in g.commands('rev-parse')]
        self.assertEqual(set(revs), {p, e})
        self.assertEqual(revs[-3:], [p, p, p])

    def test_a_contract_that_names_no_entity_leaves_the_open_gap(self):
        for state in ('', 'input_state:\n  base: x\n', 'input_state:\n  intent_versions: {}\n'):
            a = load(*scenario(contract=contract_text(state)))
            self.assertEqual(a['result'], 'present', state)
            self.assertIsNone(a['sources']['intent_versions'])
            self.assertEqual(a['provenance'][-1],
                             {'source': 'intent_versions', 'state': 'open gap: the contract names no entity'})

    def test_a_contract_refused_by_contract_at(self):
        for contract in (None, 'task: TASK-158\n', contract_text(entities_state({'.github/x.md': 'a' * 64}))):
            self.refused(load(*scenario(contract=contract)), 'contract')
        g, p, e = scenario(contract=None)
        expected = base_inputs.contract_at(ROOT, e, TASK, g)[1][0]
        self.assertEqual(self.refused(load(g, p, e), 'contract'), expected[:200])

    def test_an_input_state_or_intent_versions_of_another_type(self):
        for state in ('input_state: null\n', 'input_state:\n  - a\n', 'input_state:\n  intent_versions: x\n',
                      'input_state:\n  intent_versions: []\n', 'input_state:\n  intent_versions:\n    - a\n'):
            self.refused(load(*scenario(contract=contract_text(state))), 'intent')

    def test_a_hundred_entities_are_taken_and_a_hundred_and_one_refused_before_a_read(self):
        traced = {'docs/e%03d.md' % n: 'entity %d\n' % n for n in range(100)}
        a = load(*intent_scenario(traced=traced))
        self.assertEqual(len(a['sources']['intent_versions']), 100)
        traced['docs/e100.md'] = 'entity 100\n'
        g, p, e = intent_scenario(traced=traced)
        detail = self.refused(load(g, p, e), 'intent')
        self.assertIn('100', detail)
        self.assertEqual([c[1][-1] for c in g.commands('rev-parse')].count(p), 4)

    def test_a_decision_matrix_that_is_not_read(self):
        g, p, e = intent_scenario()
        files = dict(REAL, **{'docs/a.md': 'alpha\n', 'src/x.py': 'x'})
        g2 = Git()
        p2 = g2.commit(g2.tree_of(files), message='policy\n')
        e2 = g2.commit(g2.tree_of(dict(files, **{CONTRACT_PATH: contract_text(entities_state({'docs/a.md': sha('alpha\n')}))})),
                       parents=(p2,), message=message_of())
        g2.diffs[e2] = b'src/x.py\x00'
        detail = self.refused(load(g2, p2, e2), 'intent')
        self.assertTrue(detail.endswith(' is missing'), detail)

    def test_a_refusal_of_the_mapper_begins_with_its_reason(self):
        detail = self.refused(load(*intent_scenario(dm='# DM\n')), 'intent')
        self.assertTrue(detail.startswith('no_row: '), detail)
        two = '%s\n%s\n' % (dm_row('docs/a.md', 'alpha\n', 3), dm_row('docs/a.md', 'alpha\n', 4))
        detail = self.refused(load(*intent_scenario(traced={'docs/a.md': 'alpha\n'}, dm=two)), 'intent')
        self.assertTrue(detail.startswith('revisions: '), detail)
        state = entities_state({'docs/a.md': 'a' * 63})
        detail = self.refused(load(*intent_scenario(state=state)), 'intent')
        self.assertTrue(detail.startswith('entity: '), detail)

    def test_a_traced_file_that_is_not_read_or_not_utf8_or_too_big(self):
        state = entities_state({'docs/a.md': sha('alpha\n'), 'docs/c.md': sha('gone\n')})
        dm = '%s\n%s\n' % (dm_row('docs/a.md', 'alpha\n'), dm_row('docs/c.md', 'gone\n'))
        detail = self.refused(load(*intent_scenario(traced={'docs/a.md': 'alpha\n'}, dm=dm, state=state)), 'intent')
        self.assertTrue(detail.endswith(' is missing'), detail)
        data = b'\xff\xfe'
        digest = hashlib.sha256(data).hexdigest()
        row = '| A1 | `docs/a.md` revision 3 (%s) |\n' % digest
        a = load(*intent_scenario(traced={'docs/a.md': data}, dm=row, state=entities_state({'docs/a.md': digest})))
        self.assertIn('UTF-8', self.refused(a, 'intent'))
        folder = entities_state({'docs': sha('alpha\n')})
        a = load(*intent_scenario(traced={'docs/a.md': 'alpha\n'}, dm=dm_row('docs', 'alpha\n') + '\n', state=folder))
        self.assertIn('not a blob', self.refused(a, 'intent'))
        big = 'x' * (base_files.MAX_BYTES + 1)
        a = load(*intent_scenario(traced={'docs/a.md': big}))
        self.assertIn('MAX_BYTES', self.refused(a, 'intent'))

    def test_a_traced_file_whose_bytes_differ_is_stale(self):
        state = entities_state({'docs/a.md': sha('old\n')})
        a = load(*intent_scenario(traced={'docs/a.md': 'new\n'}, dm=dm_row('docs/a.md', 'old\n') + '\n', state=state))
        self.assertTrue(self.refused(a, 'intent').startswith('stale'))

    def test_a_task_that_changes_a_file_it_traces(self):
        """D-7119 C3: the policy ref that holds the base bytes gives the version; one that holds the changed bytes is stale."""
        state = entities_state({'docs/a.md': sha('base\n')})
        dm = dm_row('docs/a.md', 'base\n') + '\n'
        g, p, e = intent_scenario(traced={'docs/a.md': 'base\n'}, dm=dm, state=state, changed=('docs/a.md',),
                                  evaluated={'docs/a.md': 'changed\n'})
        a = load(g, p, e)
        self.assertEqual(a['sources']['intent_versions'], {'docs/a.md': 'v3'})
        g, p, e = intent_scenario(traced={'docs/a.md': 'changed\n'}, dm=dm, state=state, changed=('docs/a.md',))
        self.assertTrue(self.refused(load(g, p, e), 'intent').startswith('stale'))

    def test_contract_at_is_given_the_read_of_the_call(self):
        real = base_inputs.contract_at
        g, p, e = scenario()
        with mock.patch.object(base_inputs, 'contract_at', wraps=real) as spy:
            self.assertEqual(load(g, p, e)['result'], 'present')
        self.assertEqual(spy.call_args.args, (ROOT, e, TASK, g))
        g, p, e = scenario()
        with mock.patch.object(gitread, 'run', g), mock.patch.object(base_inputs, 'contract_at', wraps=real) as spy:
            self.assertEqual(ES.load_sources(ROOT, p, e, TASK, [GOOD_LOG])['result'], 'present')
        self.assertEqual(spy.call_args.args, (ROOT, e, TASK, None))

    def test_the_order_of_the_new_steps(self):
        a = load(*scenario(contract=None), ci_logs=[log_of('checks\tRun\t' + STAMP + ' none')])
        self.assertEqual(reason_of(a), 'pin')
        self.assertEqual(reason_of(load(*scenario(contract=None), task_id='TASK-999')), 'git')
        g, p, e = scenario(contract='task: TASK-158\n')
        self.assertEqual(reason_of(load(g, p, e)), 'contract')
        both = 'task: TASK-158\ninput_state:\n  intent_versions: x\n'
        self.assertEqual(reason_of(load(*scenario(contract=both))), 'contract')

    def test_an_unexpected_error_in_the_new_steps_is_argument(self):
        with mock.patch.object(intent_map, 'map_intent_versions', side_effect=LookupError('x')):
            a = load(*intent_scenario())
        self.assertEqual(self.refused(a, 'argument'), 'an unexpected error: LookupError')

    def test_the_mapped_answer_is_checked_and_passes_the_gap_check_of_the_next_step(self):
        a = load(*intent_scenario())
        self.assertIsNone(evaluation_derive.plain_data_problem(a))
        contract = {'traces_to': ['G1'], 'risk': 'low', 'owner_kept_act': 'false', 'verification_plan': [{'gate': 'G1'}],
                    'autonomy': {}}
        made = eval_inputs.eval_inputs(TASK, 'b' * 40, 'a' * 40, contract, 'c' * 64, a['changed_paths'], [], a['sources'],
                                       [], 'recorder')
        self.assertNotEqual(made['refusal']['reason'], 'gap', made['refusal'])


OWN_RULES, OWN_ARTICLES = ES.OWN_FILES
RULES = ('policy_version: v7\nrisk_rules:\n  - match: { paths: ["docs/**", "*.md"] }\n    risk: low\n'
         '  - match: { paths: ["**/*.py"] }\n    risk: medium\n'
         '  - match: { paths: ["app/Pay/**"] }\n    risk: critical\n')
PARTS = 'parts: []\n'
MARKED = ('parts:\n  - id: door\n    folder: "app"\n    paths: ["app/door/**"]\n    languages: []\n    tools: []\n'
          '    tags: ["auth"]\n')
ARTICLES = ('version: v2\nconstitution:\n  - id: INV-001\n    category: correctness\n    rule: "One"\n'
            '    check: judgment\n    evidence_required: [human_review, ai_review]\n    severity: blocking\n'
            '  - id: SEC-002\n    category: security\n    rule: "Two"\n    check: partial\n'
            '    evidence_required: [property_test]\n    severity: blocking\n    scope: { paths: ["app/Core/**"] }\n'
            '  - id: SEC-003\n    category: security\n    rule: "evidence_required: [lint]"\n    check: deterministic\n'
            '    severity: blocking\n')


class TheOwnFilesOfAProject(Base):
    """TASK-402: a project that states rules of its own is judged by them and by its own constitution."""

    def own(self, rules=RULES + PARTS, articles=ARTICLES, changed=('app/x.py',), **more):
        files = {OWN_RULES: rules, OWN_ARTICLES: articles, GOVERNOR: REAL[GOVERNOR]}
        files.update(more.pop('files', {}))
        return load(*scenario(files={k: v for k, v in files.items() if v is not None}, changed=changed), **more)

    def risk(self, answer):
        """The class and the profile that the governor derives from the sources for the changed paths."""
        values = {k: v for k, v in answer['sources'].items() if k != 'intent_versions'}
        got = governor.derive_inputs(dict(values, changed_paths=answer['changed_paths'], contract={
            'traces_to': ['G1'], 'risk': 'low', 'owner_kept_act': False, 'verification_plan': ['G1']}))
        return got['risk'], got['evidence_profile']

    def test_the_sources_of_a_project_with_rules_of_its_own(self):
        """TASK-402 AC1: the twelve sources in their order, no level, and the provenance of the two files."""
        a = self.own()
        self.assertEqual((a['result'], list(a['sources'])), ('present', list(KEYS)), a['findings'])
        s = a['sources']
        text = project_rules.rules_text(RULES + PARTS)['text']
        self.assertEqual(s['risk_rules'], scope_reconcile.rules_from_policy(text))
        self.assertEqual((s['policy_version'], s['level_version']), ('v7', 'L1:v7'))
        self.assertEqual(s['articles'], [
            {'id': 'INV-001', 'scope': ['**'], 'evidence_required': ['human_review', 'ai_review']},
            {'id': 'SEC-002', 'scope': ['app/Core/**'], 'evidence_required': ['property_test']}])
        fixed = evaluation_policy.read_evaluation_policy(REAL[POLICY])['sources']['default_profiles']
        self.assertEqual(s['default_profiles'], {k: fixed[k] for k in ('low', 'medium')})
        self.assertEqual((s['owner_kept_rules'], s['requirement_profiles'], s['delegation']), ([], [], False))
        self.assertEqual(s['auto_accept'], dict.fromkeys(('low', 'medium', 'high', 'critical'), False))
        prov = a['provenance']
        self.assertEqual([x.get('path') for x in prov[:4]], [OWN_RULES, OWN_ARTICLES, None, GOVERNOR])
        self.assertEqual(prov[0]['sha256'], hashlib.sha256((RULES + PARTS).encode('utf-8')).hexdigest())
        self.assertEqual(prov[1]['sha256'], hashlib.sha256(ARTICLES.encode('utf-8')).hexdigest())
        self.assertEqual((prov[2]['source'], prov[2]['ids']), ('articles', ['SEC-003']))

    def test_the_files_of_this_repository_give_nothing_there(self):
        """TASK-402 AC1: with the policy and the risk rules of gov-AIEOS beside them the answer is the same one, so no
        delegation and no profile comes from them; and without articles there is no note."""
        both = self.own(files={POLICY: REAL[POLICY], RISK: REAL[RISK]})
        self.assertEqual(both['sources'], self.own()['sources'])
        self.assertNotIn(POLICY, [x.get('path') for x in both['provenance']])
        a = self.own(articles='version: v1\nconstitution: []\n')
        self.assertEqual((a['result'], a['sources']['articles']), ('present', []))
        self.assertEqual([x for x in a['provenance'] if x.get('source') == 'articles'], [])

    def test_a_policy_file_without_rules_leaves_the_fixed_files_in_force(self):
        """TASK-402 AC2: with a policy file that names neither key the answer is the one without that file."""
        text = file_text(OWN_RULES)
        self.assertEqual(project_rules.rules_text(text)['result'], 'absent')
        a, b = load(*scenario(files=dict(REAL, **{OWN_RULES: text}))), load()
        self.assertEqual(a['sources'], b['sources'])
        kept = [[{k: v for k, v in x.items() if k not in ('commit', 'evaluated_commit')} for x in y['provenance']]
                for y in (a, b)]
        self.assertEqual(kept[0], kept[1])
        self.assertTrue(all('sha256' in x for x in kept[0][:3]), kept[0])

    def test_what_is_refused_is_never_read_as_absent(self):
        """TASK-402 AC2: with every fixed file there, rules out of form, rules below the floor, no line on parts, a key
        that nothing reads and a constitution that is missing or out of form are each refused."""
        for name, rules, articles, reason in (
                ('out of form', RULES.replace('    risk: low', '    risk: none') + PARTS, ARTICLES, 'rules'),
                ('below the floor', RULES.replace('"*.md"', '"app/**"') + PARTS, ARTICLES, 'rules'),
                ('no line on parts', RULES, ARTICLES, 'rules'),
                ('both keys misspelt', RULES.replace('version:', 'versio:').replace('rules:', 'rule:'), ARTICLES,
                 'rules'),
                ('a profile of its own', RULES + PARTS + 'default_profiles:\n  low: []\n', ARTICLES, 'policy'),
                ('no constitution', RULES + PARTS, None, 'policy'),
                ('a constitution out of form', RULES + PARTS, 'x', 'policy')):
            with self.subTest(name):
                fixed = dict(REAL, **{scope_reconcile.CONSTITUTION_PATH: 'x'})
                self.assertIn(writer.STATE_DIR, self.refused(self.own(rules, articles, files=fixed), reason))

    def test_an_own_file_that_is_not_read_is_refused_as_read(self):
        """TASK-402 AC2: bytes that are no UTF-8 in either file are refused as a file that was not read."""
        for path in (OWN_RULES, OWN_ARTICLES):
            with self.subTest(path):
                self.assertIn(path, self.refused(self.own(files=dict(REAL, **{path: b'\xff\xfe\x00'})), 'read'))

    def test_a_project_without_the_governor_is_refused_there(self):
        """TASK-402 AC2: what judges is still looked for in the project, so another project gets no evaluation yet."""
        self.assertIn('src is missing', self.refused(self.own(files={GOVERNOR: None}), 'read'))

    def test_the_class_and_the_evidence_that_follow(self):
        """TASK-402 AC3: what the governor derives: a marked part is high, which has no profile; the floor holds;
        letters raise a class and add an article and give no class to a path that no rule meets as it is written."""
        one = [{'dimension': 'functional', 'evidence_types': ['unit_test']},
               {'dimension': 'architecture', 'evidence_types': ['deterministic_rule']},
               {'dimension': 'INV-001', 'evidence_types': ['human_review', 'ai_review']}]
        core = one + [{'dimension': 'SEC-002', 'evidence_types': ['property_test']}]
        for changed, rules, want in (
                (('app/x.py',), PARTS, ('medium', one)),
                (('app/Core/x.py',), PARTS, ('medium', core)), (('app/core/x.py',), PARTS, ('medium', core)),
                (('app/Pay/x.py',), PARTS, ('critical', None)), (('app/pay/x.py',), PARTS, ('critical', None)),
                (('app/door/x.py',), MARKED, ('high', None)), (('app/Door/x.py',), MARKED, ('high', None)),
                (('app/door/x.py',), PARTS, ('medium', one)),
                (('app/Contracts/x.py',), PARTS, ('critical', None)),
                (('Docs/x.txt',), PARTS, (None, None)), (('app/pay/x.txt',), PARTS, (None, None)),
                (('docs/a.txt', 'app/pay/x.py'), PARTS, ('critical', None))):
            with self.subTest(changed, rules=rules):
                self.assertEqual(self.risk(self.own(RULES + rules, changed=changed)), want)

    def test_letters_reach_no_other_changed_path(self):
        """TASK-402 AC3: a path at the root or with stars in its name, met by a rule only in other letters, would as a
        pattern meet another changed path that this rule does not meet: refused. Without that other path it is not."""
        rule = '  - match: { paths: [%s] }\n    risk: %s\n'
        rules = RULES + rule % ('"Lib/**", "Kit/**", "Pot/**", "pot/a/x.c"', 'critical')
        rules += rule % ('"lib/**", "kit/*/x.c", "pot/**"', 'medium') + PARTS
        self.assertEqual(self.risk(self.own(rules, changed=('pot/*/x.c', 'pot/a/x.c')))[0], 'critical')
        for own, other in (('lib', 'app/lib'), ('kit/**/x.c', 'kit/a/b/x.c')):
            with self.subTest(own):
                self.assertIn(other, self.refused(self.own(rules, changed=(own, other)), 'rules'))
                self.assertEqual(self.risk(self.own(rules, changed=(own, 'app/x.py')))[0], 'critical')

    def test_a_change_of_the_rules_or_of_the_constitution_is_refused(self):
        """TASK-402 AC3: in a project with rules of its own and in this repository, in any letters, and also when it is
        the change that first puts rules there; a file beside them is no such change."""
        for path in (OWN_RULES, OWN_ARTICLES, OWN_RULES.upper(), OWN_ARTICLES.replace('c', 'C')):
            with self.subTest(path):
                self.assertIn(path, self.refused(self.own(changed=('app/x.py', path)), 'policy'))
                self.assertIn(path, self.refused(load(*scenario(changed=(path,))), 'policy'))
        self.assertEqual(self.own(changed=(OWN_RULES + '.txt',))['result'], 'present')

    def test_an_own_file_that_is_a_link_or_a_folder_is_refused_as_read(self):
        """TASK-402 AC2: a link or a folder in the place of either file is never taken for a missing file."""
        for path in (OWN_RULES, OWN_ARTICLES):
            for there in (('120000', b'other.yaml'), {'x': 'x'}):
                with self.subTest(path, there=there):
                    self.assertIn(path, self.refused(self.own(files=dict(REAL, **{path: there})), 'read'))

    def test_letters_outside_ascii_are_taken_as_equal_too(self):
        """TASK-402 AC3: a pattern holds letters of ASCII alone and a path may hold others: there a sharp s is taken as
        two letters s, and a long s as an s."""
        rules = RULES + '  - match: { paths: ["app/Strasse/**"] }\n    risk: critical\n' + PARTS
        for changed, want in (('app/stra\u00dfe/x.py', 'critical'), ('app/stra\u00dfse/x.py', 'medium')):
            with self.subTest(changed):
                self.assertEqual(self.risk(self.own(rules, changed=(changed,)))[0], want)
        for path in (OWN_RULES, OWN_ARTICLES):
            path = path.replace('s/', '\u017f/')
            with self.subTest(path):
                self.assertIn(path, self.refused(self.own(changed=(path,)), 'policy'))

    def test_an_owner_kept_rule_would_change_no_decision_there(self):
        """TASK-402 AC1: no owner-kept rule is given. With nothing delegated the approval of the person counts and that
        of the decision agent does not, with such a rule for the changed path and without one."""
        answer = self.own(articles='version: v1\nconstitution: []\n')
        values = {k: v for k, v in answer['sources'].items() if k != 'intent_versions'}
        self.assertEqual(values['owner_kept_rules'], [])
        request = {'task_id': TASK, 'task_content_hash': 'c' * 64, 'evaluated_commit': 'a' * 40,
                   'intent_versions': {'SPEC-001': 'v2'}, 'task_state': 'IN_REVIEW',
                   'changed_paths': answer['changed_paths'], 'retry_count': {'used': 0, 'limit': 2}}
        records = [{'record_id': name, 'fact_kind': 'observation', 'source_class': 'deterministic_tool_external_ci',
                    'recorder': 'external CI', 'subject': TASK, 'commit': 'a' * 40, 'outcome': 'pass',
                    'intent_versions': {'SPEC-001': 'v2'}, 'evidence_type': kind, 'dimension': dimension, **more}
                   for name, kind, dimension, more in (
                       ('g0', 'scope_check', 'scope', {'gate': 'G0'}), ('g1', 'build', 'functional', {'gate': 'G1'}),
                       ('u', 'unit_test', 'functional', {}), ('d', 'deterministic_rule', 'architecture', {}))]
        for kept in ([], [{'match': ['app/**']}]):
            inputs = governor.derive_inputs(dict(
                values, owner_kept_rules=kept, changed_paths=answer['changed_paths'], contract={
                    'traces_to': ['SPEC-001'], 'risk': 'low', 'owner_kept_act': False, 'verification_plan': ['G1']}))
            self.assertEqual((inputs['owner_kept_act'], inputs['weakens_evidence']), (bool(kept), False))
            for source, want in (('human_authority', 'ACCEPTED'), ('decision_agent', 'IN_REVIEW')):
                with self.subTest(source, kept=kept):
                    approval = {'record_id': 'a', 'fact_kind': 'authority', 'source_class': source, 'subject': TASK,
                                'recorder': 'an approver', 'decision_ref': 'D-1',
                                'approval_binding': {'kind': 'acceptance', 'hash': 'c' * 64}}
                    got = governor.evaluate(request, inputs, records + [approval])
                    self.assertEqual((got['decision'], got['next_task_state']), ('NEEDS_REVIEW', want))


class AC7TheModule(unittest.TestCase):
    def tree(self):
        return ast.parse(SRC.read_bytes().decode('utf-8'))

    def test_the_imports_are_a_subset(self):
        names = set()
        for node in ast.walk(self.tree()):
            if isinstance(node, ast.Import):
                names.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                self.assertEqual(node.module, 'aieos_bootstrap')
                names.update(a.name for a in node.names)
        self.assertLessEqual(names, {'hashlib', 'json', 're', 'base_files', 'base_inputs', 'evaluation',
                                     'evaluation_derive', 'evaluation_policy', 'gitread', 'intent_files', 'intent_map',
                                     'scope_reconcile', 'governor', 'project_constitution', 'project_rules'})

    def test_no_name_of_a_process_a_file_or_a_dynamic_call(self):
        banned = {'open', 'eval', 'exec', 'compile', 'input', 'breakpoint', '__builtins__', '__import__'}
        modules = {'tempfile', 'shutil', 'subprocess', 'importlib', 'pickle', 'code', 'builtins', 'os', 'sys', 'time',
                   'datetime', 'socket', 'pathlib'}
        for node in ast.walk(self.tree()):
            if isinstance(node, ast.Name):
                self.assertNotIn(node.id, banned)
                self.assertNotIn(node.id, modules)
            if isinstance(node, ast.Attribute):
                self.assertNotEqual(node.attr, 'open')
                self.assertNotIn(node.attr, ('write', 'write_text', 'write_bytes', 'unlink', 'mkdir'))
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == 'replace':
                self.assertGreater(len(node.args), 1)

    def test_no_string_holds_a_dot_before_the_name_of_the_project(self):
        needle = '.' + 'aieos'
        for node in ast.walk(self.tree()):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                self.assertNotIn(needle, node.value.lower())

    def test_no_string_names_a_measure_folder_or_a_fixture_set(self):
        text = SRC.read_bytes().decode('utf-8')
        for word in ('native' + '/', 'bench' + '/', 'fixtures' + '_rc'):
            self.assertNotIn(word, text)

    def test_the_words_of_the_rules_on_words_are_not_in_the_module(self):
        text = SRC.read_bytes().decode('utf-8')
        for word in ('MEAS' + 'URED', 'ENFOR' + 'CED', 'GUARAN' + 'TEED', 'va' + 'lid', 'acc' + 'epted', 'appr' + 'oved'):
            self.assertNotIn(word, text)

    def test_the_module_has_no_function_that_is_not_listed(self):
        public = sorted(n for n in dir(ES) if not n.startswith('_') and callable(getattr(ES, n))
                        and getattr(getattr(ES, n), '__module__', '') == ES.__name__)
        self.assertEqual(public, ['load_sources', 'parse_json', 'pinned_governor'])

    def test_the_signature_of_load_sources(self):
        code = ES.load_sources.__code__
        self.assertEqual(code.co_varnames[:code.co_argcount],
                         ('repo', 'policy_ref', 'evaluated_commit', 'task_id', 'ci_logs', 'read', 'max_commits'))
        self.assertEqual(ES.load_sources.__defaults__, (None, 1000))

    def test_a_mutation_of_the_standin_changes_the_answer(self):
        g, p, e = scenario()
        before = load(g, p, e)
        g.diffs[e] = b'docs/specs/other.md\x00'
        after = load(g, p, e)
        self.assertNotEqual(before['changed_paths'], after['changed_paths'])


REQ2_PATH = '.aieos/intent/requirements/REQ-2.md'
SPEC_PATH = '.aieos/intent/specs/SPEC-1.md'
REQ_P = ('---\nid: REQ-1\nversion: v2\ntitle: T\nevidence_profile:\n  security: [human_security_review]\n'
         '  architecture: [human_review]\n---\n')
REQ2_P = '---\nid: REQ-2\nversion: v1\ntitle: T\n---\n'
SPEC_P = '---\nid: SPEC-1\nversion: v1\ntitle: S\ntraces_to: [REQ-1, REQ-2]\n---\n'
OWN = [{'dimension': 'architecture', 'evidence_types': ['human_review']},
       {'dimension': 'security', 'evidence_types': ['human_security_review']}]
POLICY_EMPTY = 'requirement_profiles: []\n'
POLICY_REQ2 = ('requirement_profiles:\n  - id: REQ-2\n    add:\n'
               '      - {dimension: data, evidence_types: [data_check]}\n')
DATA = [{'dimension': 'data', 'evidence_types': ['data_check']}]


class TASK358TracedProfiles(Base):
    """TASK-358: the profile of a traced requirement is in the evaluation."""

    def run_with(self, traces, files, state='', policy=POLICY_EMPTY, evaluated=None):
        base = dict(REAL, **files)
        self.assertEqual(base[POLICY].count(POLICY_EMPTY), 1)
        base[POLICY] = base[POLICY].replace(POLICY_EMPTY, policy)
        text = contract_text(state).replace('  - docs/a.md\n', ''.join('  - %s\n' % t for t in traces))
        g = Git()
        p = g.commit(g.tree_of(base), message='policy\n')
        tree = dict({'docs/a.md': 'x'}, **dict(base, **{CONTRACT_PATH: text, 'src/x.py': 'x'}))
        tree.update(evaluated or {})
        e = g.commit(g.tree_of(tree), parents=(p,), message=message_of())
        g.diffs[e] = b'src/x.py\x00'
        return load(g, p, e), p

    def present(self, traces, files, **over):
        a, p = self.run_with(traces, files, **over)
        self.assertEqual(a['result'], 'present', a['findings'])
        return a, p

    def test_a_traced_requirement_adds_its_profile_under_its_id(self):
        for state in ('', entities_state({'REQ-1': 'v2'})):
            a, p = self.present(['REQ-1'], {REQ_PATH: REQ_P}, state=state)
            self.assertEqual(a['sources']['requirement_profiles'], [{'id': 'REQ-1', 'add': OWN}])
            self.assertEqual([x['commit'] for x in a['provenance'] if x.get('path') == REQ_PATH], [p])

    def test_the_files_are_read_at_the_policy_ref_and_not_at_the_evaluated_commit(self):
        a, _ = self.present(['SPEC-1'], {SPEC_PATH: SPEC_P, REQ_PATH: REQ_P, REQ2_PATH: REQ2_P},
                            evaluated={SPEC_PATH: 'x\n', REQ_PATH: REQ_PATH, REQ2_PATH: 'x\n'})
        self.assertEqual(a['sources']['requirement_profiles'], [{'id': 'SPEC-1', 'add': OWN}])
        self.assertEqual([x['path'] for x in a['provenance'] if x.get('path', '').startswith('.aieos/')],
                         [SPEC_PATH, REQ_PATH, REQ2_PATH])

    def test_a_requirement_without_a_profile_adds_nothing(self):
        a, _ = self.present(['REQ-2'], {REQ2_PATH: REQ2_P})
        self.assertEqual(a['sources']['requirement_profiles'], [])

    def test_the_profile_counts_in_derive_inputs(self):
        a, _ = self.present(['SPEC-1', 'REQ-1'], {SPEC_PATH: SPEC_P, REQ_PATH: REQ_P, REQ2_PATH: REQ2_P},
                            policy=POLICY_REQ2)
        sources = a['sources']
        self.assertEqual([x['id'] for x in sources['requirement_profiles']], ['REQ-2', 'SPEC-1', 'SPEC-1', 'REQ-1'])
        values = dict(sources, contract={'traces_to': ['SPEC-1', 'REQ-1'], 'risk': 'high', 'owner_kept_act': False,
                                         'verification_plan': ['G0']}, changed_paths=a['changed_paths'])
        del values['intent_versions']
        profile = {x['dimension']: x['evidence_types']
                   for x in governor.derive_inputs(values)['evidence_profile']}
        for dimension, kind in (('security', 'human_security_review'), ('architecture', 'human_review'),
                                ('data', 'data_check')):
            self.assertEqual(profile[dimension].count(kind), 1, profile)
        for entry in sources['default_profiles']['high']:
            self.assertLessEqual(set(entry['evidence_types']), set(profile[entry['dimension']]))

    def test_a_policy_profile_of_a_requirement_named_by_a_specification_counts(self):
        files = {SPEC_PATH: SPEC_P, REQ_PATH: REQ_P, REQ2_PATH: REQ2_P}
        a, _ = self.present(['SPEC-1'], files, policy=POLICY_REQ2)
        self.assertEqual(a['sources']['requirement_profiles'],
                         [{'id': 'REQ-2', 'add': DATA}, {'id': 'SPEC-1', 'add': OWN}, {'id': 'SPEC-1', 'add': DATA}])
        seen, stack = set(), [a]
        while stack:
            item = stack.pop()
            if type(item) in (dict, list):
                self.assertNotIn(id(item), seen)
                seen.add(id(item))
                stack.extend(item.values() if type(item) is dict else item)

    def test_an_open_gap_stays_an_open_gap(self):
        files = {SPEC_PATH: SPEC_P, REQ_PATH: REQ_P, REQ2_PATH: REQ2_P}
        a, _ = self.present(['SPEC-1'], files, policy='requirement_profiles: gap\n')
        self.assertIsNone(a['sources']['requirement_profiles'])
        a, _ = self.run_with(['SPEC-1'], {}, policy='requirement_profiles: gap\n')
        self.refused(a, 'intent')

    def test_an_absent_or_refused_file_is_refused(self):
        good = {SPEC_PATH: SPEC_P, REQ_PATH: REQ_P, REQ2_PATH: REQ2_P}
        for traces, files, word in (
                (['REQ-1'], {}, 'is missing'),
                (['REQ-1'], {REQ_PATH: 'x\n'}, 'no front-matter block'),
                (['docs/a.md', 'REQ-1'], {'docs/a.md': 'a\n'}, 'is missing'),
                (['SPEC-1'], {}, 'is missing'),
                (['SPEC-1'], {SPEC_PATH: SPEC_P, REQ_PATH: REQ_P}, 'is missing'),
                (['SPEC-1'], dict(good, **{REQ2_PATH: 'x\n'}), 'no front-matter block')):
            a, _ = self.run_with(traces, files)
            self.assertIn(word, self.refused(a, 'intent'), traces)

    def test_a_path_into_the_intent_folder_is_refused(self):
        for entry in (REQ_PATH, REQ_PATH + '#AC1', './' + REQ_PATH, '.AIEOS/intent', '.aieos\\intent\\x'):
            a, _ = self.run_with([entry], {REQ_PATH: REQ_P})
            self.assertIn('by its path', self.refused(a, 'intent'), entry)

    def test_an_id_written_another_way_is_refused(self):
        for entry in ('req-1', 'REQ-1.md', './REQ-1', 'REQ-1#AC1'):
            a, _ = self.run_with([entry], {REQ_PATH: REQ_P})
            self.assertIn('an id written another way', self.refused(a, 'intent'), entry)

    def test_an_absolute_path_into_the_intent_folder_is_refused(self):
        for entry in ('E:/x/' + REQ_PATH, '/x/' + REQ_PATH):
            a, _ = self.run_with([entry], {REQ_PATH: REQ_P})
            self.assertIn('by its path', self.refused(a, 'intent'), entry)

    def test_an_ordinary_path_is_evaluated_as_before(self):
        # A guard against a refusal of too much: it passes without the refusals too.
        for entry in ('docs/REQ-1.md', 'docs/a.md', 'docs/a.md#part'):
            a, _ = self.present([entry], {}, evaluated={'docs/REQ-1.md': 'x'})
            self.assertEqual(a['sources']['requirement_profiles'], [], entry)


class TASK359NamedEntries(Base):
    """TASK-359: a traces_to entry that is no id names a file that is read at the evaluated commit."""

    run_with = TASK358TracedProfiles.run_with

    def refused_naming(self, a, entry):
        self.assertIn('traces_to names no file that is read at the evaluated commit: ' + entry.strip('"'),
                      self.refused(a, 'intent'), entry)

    def test_an_entry_that_names_no_file_is_refused(self):
        # "docs/a b.md" is committed here: the reader refuses its name, for the space.
        for entry in ('docs/missing.md', 'docs', 'docs/*.md', 'REQ_1', 'REQ-1/', 'file:///E:/x/docs/a.md',
                      '~/x/docs/a.md', 'E:/x/docs/a.md', 'docs/a b.md', '"#AC1"'):
            a, _ = self.run_with([entry], {}, evaluated={'docs/a b.md': 'x'})
            self.refused_naming(a, entry)

    def test_an_entry_that_names_no_file_is_refused_with_intent_versions_too(self):
        state = entities_state({'REQ-1': 'v2'})
        a, _ = self.run_with(['REQ-1', 'docs/missing.md'], {REQ_PATH: REQ_P}, state=state)
        self.refused_naming(a, 'docs/missing.md')

    def test_a_file_that_stands_at_the_policy_ref_only_is_refused(self):
        base = dict(REAL, **{'docs/old.md': 'x'})
        text = contract_text().replace('  - docs/a.md\n', '  - docs/old.md\n')
        g = Git()
        p = g.commit(g.tree_of(base), message='policy\n')
        e = g.commit(g.tree_of(dict(REAL, **{CONTRACT_PATH: text, 'src/x.py': 'x'})), parents=(p,), message=message_of())
        g.diffs[e] = b'src/x.py\x00'
        self.refused_naming(load(g, p, e), 'docs/old.md')

    def test_a_file_of_the_evaluated_commit_is_accepted_and_adds_no_provenance(self):
        # A guard against a refusal of too much and against a new provenance entry: it passes without the check too.
        plain, _ = self.run_with(['docs/a.md'], {})
        for entry in ('docs/new.md', 'docs/new.md#AC1'):
            a, _ = self.run_with([entry], {}, evaluated={'docs/new.md': 'x'})
            self.assertEqual(a['result'], 'present', a['findings'])
            self.assertEqual([x for x in a['provenance'] if x.get('path') == 'docs/new.md'], [], entry)
            self.assertEqual(len(a['provenance']), len(plain['provenance']), entry)
            self.assertEqual(a['sources'], plain['sources'], entry)
            self.assertEqual(a['changed_paths'], plain['changed_paths'], entry)
            self.assertEqual([sorted(x) for x in a['provenance']], [sorted(x) for x in plain['provenance']], entry)

    def test_the_read_at_the_policy_ref_of_a_path_key_still_refuses_its_bytes_and_size(self):
        # The evaluated commit holds a good docs/a.md, so the refusal is that of the read at the policy ref.
        data = b'\xff\xfe'
        digest = hashlib.sha256(data).hexdigest()
        row = '| A1 | `docs/a.md` revision 3 (%s) |\n' % digest
        big = 'x' * (base_files.MAX_BYTES + 1)
        for word, over in (('UTF-8', dict(traced={'docs/a.md': data}, dm=row,
                                          state=entities_state({'docs/a.md': digest}))),
                           ('MAX_BYTES', dict(traced={'docs/a.md': big}))):
            detail = self.refused(load(*intent_scenario(evaluated={'docs/a.md': 'x'}, **over)), 'intent')
            self.assertIn(word, detail)
            self.assertNotIn('traces_to names', detail, word)

    def test_the_forms_are_refused_before_the_names_and_the_names_before_the_ids(self):
        a, _ = self.run_with(['docs/missing.md', 'ADR-1'], {})
        self.assertIn('traces_to holds the ADR id ADR-1', self.refused(a, 'intent'))
        a, _ = self.run_with(['REQ-1', 'docs/missing.md'], {})
        self.refused_naming(a, 'docs/missing.md')

    def test_an_entry_that_is_no_text_is_left_to_the_next_step(self):
        a, _ = self.run_with(['a: b'], {})
        self.assertEqual(a['result'], 'present', a['findings'])


class TASK365TheLevelsOfThePolicy(Base):
    """From a policy text through load_sources, the values of eval_inputs and the governor to row 4. The repository's
    policy holds no levels and no p_cred line: the test gives the status values itself, and the evidence profile and the plan that
    decide the other half of row 4 are replaced by the pair that two gate records satisfy. The applicable articles are
    emptied."""

    TWO = ('levels:\n  low: {level: L2, change_request: CHG-0001, metrics: docs/m.md}\n'
           '  medium: L1\n  high: L1\n  critical: L1\n')

    def policy(self):
        text = REAL[POLICY]
        head, tail = text.split('\nauto_accept:\n  low: false\n', 1)
        block, rest = tail.split('\n```', 1)
        return head + '\nauto_accept:\n  low: true\n' + block + '\n' + self.TWO + '```' + rest

    def values_of(self, files):
        g, p, e = scenario(files=files, changed=('docs/History/x.md',))
        answer = load(g, p, e)
        self.assertEqual(answer['result'], 'present', answer['findings'])
        contract = {'traces_to': ['docs/a.md'], 'risk': 'low', 'owner_kept_act': 'false',
                    'verification_plan': [{'gate': 'G0', 'check': 'scope'}],
                    'autonomy': {'budgets': {'retries': '1'}}}
        sources = dict(answer['sources'], intent_versions={})
        _, values, _, refusal = eval_inputs._assemble(contract, answer['changed_paths'], sources)
        self.assertIsNone(refusal)
        return answer['sources'], values

    def decide(self, values):
        inputs = dict(governor.derive_inputs(values), applicable_articles=[], verification_plan=['G0', 'G1'],
                      evidence_profile=[{'dimension': 'functional', 'evidence_types': ['build']}])
        request = {'task_id': TASK, 'task_content_hash': 'a' * 64, 'evaluated_commit': 'b' * 40,
                   'intent_versions': {}, 'task_state': 'VERIFYING', 'changed_paths': ['docs/History/x.md'],
                   'retry_count': {'used': 0, 'limit': 1}}
        records = [{'record_id': name, 'fact_kind': 'observation', 'source_class': 'deterministic_tool_external_ci',
                    'recorder': 'external CI', 'subject': TASK, 'commit': 'b' * 40, 'intent_versions': {},
                    'gate': gate, 'evidence_type': kind, 'dimension': dimension, 'outcome': 'pass'}
                   for name, gate, kind, dimension in (('g0', 'G0', 'scope_check', 'scope'),
                                                       ('g1', 'G1', 'build', 'functional'))]
        return governor.evaluate(request, inputs, records)

    def test_row_4_needs_both_statuses(self):
        sources, values = self.values_of(dict(REAL, **{POLICY: self.policy()}))
        self.assertEqual(sources['level_version'],
                         'levels:low=L2/CHG-0001,medium=L1,high=L1,critical=L1:' + sources['policy_version'])
        out = self.decide(values)
        self.assertEqual((out['decision'], out['table_row']), ('NEEDS_REVIEW', 5), out)
        out = self.decide(dict(values, status={'P-CRED': 'PASS', 'CI_CLASS_VERIFIED': 'PASS'}))
        self.assertEqual((out['decision'], out['next_task_state'], out['table_row']), ('ACCEPT', 'ACCEPTED', 4), out)

    def test_four_classes_at_l1_stay_at_row_5_with_both_statuses(self):
        text = self.policy().replace(self.TWO, 'levels:\n  low: L1\n  medium: L1\n  high: L1\n  critical: L1\n')
        _, values = self.values_of(dict(REAL, **{POLICY: text}))
        self.assertEqual(values['levels']['low'], {'level': 'L1'})
        out = self.decide(dict(values, status={'P-CRED': 'PASS', 'CI_CLASS_VERIFIED': 'PASS'}))
        self.assertEqual((out['decision'], out['table_row']), ('NEEDS_REVIEW', 5), out)

    def test_the_p_cred_line_reaches_the_values_through_load_sources(self):
        line = 'p_cred: {result: PASS, record: docs/measurements/made-up.md}\n'
        sources, values = self.values_of(dict(REAL, **{POLICY: self.policy().replace(self.TWO, self.TWO + line)}))
        self.assertEqual(sources['p_cred'], {'result': 'PASS', 'record': 'docs/measurements/made-up.md'})
        self.assertEqual(values['status'], {'P-CRED': 'PASS'})

    def test_the_policy_of_the_repository_holds_no_levels(self):
        sources, values = self.values_of(dict(REAL))
        self.assertNotIn('levels', sources)
        self.assertNotIn('levels', values)
        self.assertEqual(sources['level_version'], 'L1:' + sources['policy_version'])


class TASK367TheCommandAtL2(Base):
    """D-11804: ``aieos evaluate`` reaches row 4 under the evidence profile that the governor derives from the
    repository's own policy text, changed in memory in three places: auto_accept of low turned to true (the switch is
    the owner's and is false in the repository), levels with low at L2, and a p_cred line. Stand-ins: Git in memory
    (with a made-up matrix row, traced document and task contract; the contract stands in its own commit below the
    task's commit), the CI intake, the reader of the CI run and the event log. The held decision and the reviews are
    made up: nothing here shows that a review happened (the limits of evaluation_intake and held_decision_record)."""

    NOW = datetime.datetime(2026, 11, 26, 12, 0, 0, tzinfo=datetime.timezone.utc)
    FENCE = {'epoch': 'e0', 'counter': 1}

    def setUp(self):
        self.build('true')

    def build(self, low):
        """The stand-ins of one run; low is the text of auto_accept of the class low."""
        line = 'p_cred: {result: PASS, record: docs/measurements/made-up.md}\n'
        levels = TASK365TheLevelsOfThePolicy
        policy = levels('test_row_4_needs_both_statuses').policy().replace(levels.TWO, levels.TWO + line)
        self.assertEqual(policy.count('\nauto_accept:\n  low: true\n'), 1)
        policy = policy.replace('\nauto_accept:\n  low: true\n', '\nauto_accept:\n  low: %s\n' % low)
        alpha = 'alpha\n'
        files = dict(REAL, **{POLICY: policy, 'docs/a.md': alpha, ES.DM_PATH: '# DM\n\n' + dm_row('docs/a.md', alpha)})
        self.git = Git()
        base = self.git.commit(self.git.tree_of(files), message='policy\n')
        contract = ('task: %s\ncontract_version: v1\nrisk: low\nowner_kept_act: false\ntraces_to:\n  - docs/a.md\n'
                    'write_set:\n  paths:\n    - docs/History/x.md\nread_set:\n  paths:\n    - docs/a.md\n'
                    'acceptance_criteria:\n  - AC1: x\nverification_plan:\n  - {gate: G0, check: scope}\n'
                    '  - {gate: G1, check: build}\n  - {gate: G1, check: lint}\ninput_state:\n  base_commit: %s\n'
                    '  intent_versions:\n    docs/a.md: %s\nautonomy:\n  budgets:\n    retries: 1\n'
                    % (TASK, base, sha(alpha)))
        held = dict(files, **{CONTRACT_PATH: contract})
        final = dict(held, **{'docs/History/x.md': 'x'})
        below = self.git.commit(self.git.tree_of(held), parents=(base,), message='contract\n')
        self.head = self.git.commit(self.git.tree_of(final), parents=(below,), message=message_of())
        for commit, old, new in ((below, files, held), (self.head, held, final)):  # each diff is computed, not typed
            self.git.diffs[commit] = b''.join(p.encode('ascii') + b'\x00' for p in sorted(set(old) | set(new))
                                              if old.get(p) != new.get(p))
        self.log = b''
        digest = hashlib.sha256(contract.encode('utf-8')).hexdigest()
        self.add('task.approved', {'contract_version': 'v1', 'contract_hash': digest, 'approval_record': 'rec-a'}, 'a1')
        self.add('task.submitted', {'commit': self.head, 'compensating': False, 'requested_model': 'model-b'}, 's1',
                 fencing_token=self.FENCE, lease={'task_id': TASK, 'fencing_token': self.FENCE,
                                                  'expires_at': self.NOW + datetime.timedelta(hours=1)})
        names = []
        for steps in gate_records.DEFAULT_CHECK_MAP.values():
            names += [n for n in steps if n not in names]
        steps = [{'name': n, 'conclusion': 'success', 'job_id': 91, 'number': i} for i, n in enumerate(names, 1)]
        said = 'checks\tG0 task detection (the contract commit on main)\t' + STAMP + ' '
        output = ('##[endgroup]', 'G0 detect: task %s contract commit %s base %s' % (TASK, below, base),
                  'G0 contract sha256 ' + digest)
        self.run_of = {'run_id': 47, 'attempt': 1, 'head_sha': self.head, 'event': 'push', 'status': 'completed',
                       'head_branch': 'task/' + TASK, 'workflow_path': '.github/workflows/aieos-checks.yml',
                       'conclusion': 'success', 'steps': steps,
                       'log': ''.join(said + text + '\n' for text in output) + GOOD_LOG}
        self.answer = {'result': 'read', 'reason': None, 'run': {
            'id': 47, 'head_sha': self.head, 'head_branch': 'task/' + TASK, 'event': 'push',
            'path': '.github/workflows/aieos-checks.yml', 'run_attempt': 1, 'status': 'completed',
            'conclusion': 'success'}, 'jobs': [{'id': 91, 'name': 'checks', 'conclusion': 'success', 'steps': [
                {'number': s['number'], 'name': s['name'], 'conclusion': 'success'} for s in steps]}]}

    def add(self, event_type, payload, event_id, **more):
        made = eventlog.append(self.log, event_type, payload, event_id, self.NOW, task_id=TASK, **more)
        self.assertEqual(made.result, 'appended', made.findings)
        self.log += made.line

    def append(self, root, event_type, payload, event_id, appended_at, recorder, task_id=None, fencing_token=None,
               expected_log_sha256=None):
        if expected_log_sha256 is not None:
            self.assertEqual(expected_log_sha256, hashlib.sha256(self.log).hexdigest())
        made = eventlog.append(self.log, event_type, payload, event_id, appended_at, task_id=task_id,
                               recorder=recorder, fencing_token=fencing_token)
        if made.result == 'appended':
            self.log += made.line
        return made

    def evaluate(self, reviews=True):
        self.add('record.added', {
            'record_id': 'held-decision-D-1-' + 'd' * 64, 'fact_kind': 'observation',
            'source_class': 'deterministic_tool_local', 'recorder': 'aieos cli decision record', 'subject': TASK,
            'evidence_type': records.HELD_DECISION_TYPE, 'held_decision': {
                'decision_id': 'D-1', 'file_sha256': 'd' * 64, 'model': 'model-d', 'session': 's', 'line': 1}}, 'h1')
        common = {'commit': self.head, 'outcome': 'pass', 'decision_ref': 'D-1'}
        entries = [dict(common, dimension=d, evidence_type='decision_agent_review', basis='made up',
                        stands_for='human_review') for d in ('GOV-004', 'GOV-005', 'OPS-002')]
        entries += [dict(common, dimension=d, evidence_type='other_model_review',
                         models={'reviewer': 'model-a', 'implementer': 'model-b'}) for d in ('SEC-002', 'OPS-003')]
        intake = {'result': 'present', 'runs': [self.run_of], 'files': [{'name': 'run-47-1.log', 'sha256': 'f' * 64}],
                  'findings': []}
        with mock.patch.object(evaluation_intake, 'read_ci_data', lambda *a: copy.deepcopy(intake)), \
                mock.patch.object(writer, 'read_log', lambda root: self.log), \
                mock.patch.object(writer, 'append_event', self.append):
            out = evaluate_command.evaluate(ROOT + '/no-such-root', ROOT, TASK, '{"run-47-1.log": "x"}',
                                            'aieos cli evaluate', self.NOW, read=self.git,
                                            reviews_text=json.dumps(entries) if reviews else None,
                                            fetch=lambda run_id: copy.deepcopy(self.answer))
        self.assertEqual(out['result'], 'evaluated', out['findings'])
        event = records.check_log(self.log).lines[-1].event
        return out, event['payload']

    def test_the_command_reaches_row_4(self):
        out, decision = self.evaluate()
        self.assertEqual((out['decision'], out['next_task_state'], decision['table_row']), ('ACCEPT', 'ACCEPTED', 4))
        self.assertEqual([entry['dimension'] for entry in decision['profile_used']],
                         ['functional', 'GOV-004', 'GOV-005', 'SEC-002', 'OPS-002', 'OPS-003'])
        payloads = [line.event['payload'] for line in records.check_log(self.log).lines]
        self.assertEqual(decision['ci_read_in_run'], [p['record_id'] for p in payloads if 'ci_fetch' in p])
        self.assertEqual(len(decision['ci_read_in_run']), 1)

    def test_without_the_reviews_the_same_command_does_not_accept(self):
        out, decision = self.evaluate(reviews=False)
        self.assertEqual((out['decision'], decision['table_row']), ('INSUFFICIENT_EVIDENCE', 3))
        missing = [kind for entry in decision['profile_used'] for kind in entry['missing_types']]
        self.assertEqual((decision['missing_gates'], missing),
                         ([], ['human_review', 'human_review', 'ai_review', 'human_review', 'ai_review']))

    def test_with_the_switch_left_off_the_same_command_does_not_accept(self):
        self.build('false')
        out, decision = self.evaluate()
        self.assertEqual((out['decision'], decision['table_row']), ('NEEDS_REVIEW', 5))


if __name__ == '__main__':
    unittest.main()
