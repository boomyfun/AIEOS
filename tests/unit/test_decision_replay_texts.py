"""Tests of the local replay of the saved texts of a logged decision.acceptance record (tasks TASK-260 and TASK-261; DEF-0137 point (1)).
The steps that the module calls are replaced by stand-ins in the classes TheCheck and TheEntry, so each test shows one decision of
check_texts or of the entry; the class TheRealSteps runs the real steps with only the shared preparation replaced. It gives no
reviews text, so the reviews step (evaluate_command._reviews and _fresh) is not run with the real steps, and neither is the
entry. The real steps are also tried by their own test modules and by the CI."""
import contextlib
import datetime
import io
import json
import pathlib
import unittest
from unittest import mock

from aieos_bootstrap import base_files, cli, decision_replay, decision_replay_texts as texts, eval_inputs
from aieos_bootstrap import evaluate_command, evaluation, evaluation_intake, evaluation_sources, eventlog, gitread, records

COMMIT = 'c' * 40
SHA = 'd' * 64
PIN = 'e' * 64
FILES = [{'name': 'run-1-1.api.json', 'sha256': 'a' * 64}, {'name': 'run-1-1.log', 'sha256': 'b' * 64}]
CI = {'head_sha': COMMIT, 'runs': [{'run_id': 1, 'attempt': 1, 'log_sha256': 'b' * 64}]}
REVIEWS_SHA = 'f' * 64


def manifest_payload(recorder=None, **changes):
    held = {'files': FILES, 'ci': CI, 'reviews_sha256': REVIEWS_SHA}
    held.update(changes)
    payload = {'evidence_type': 'evaluation_manifest', 'commit': COMMIT, 'record_id': 'm1',
               'basis': [json.dumps(held, sort_keys=True)]}
    if recorder is not None:
        payload['recorder'] = recorder
    return payload


class _Raises(Exception):
    def __init__(self, findings):
        Exception.__init__(self, 'refused')
        self.findings = findings


class TheCheck(unittest.TestCase):
    def run_check(self, payloads=None, prepared=None, files=None, made=None, reviews_text='r', given=None, fresh=(),
                  ci_text='{}', raises=None, matched=None, pin=None):
        """check_texts with every step replaced; returns (findings, the mocks by name). matched is what the CI replay's
        manifest selection (decision_replay._matched_manifests) gives; pin is what pinned_governor gives."""
        prepared = prepared if prepared is not None else {
            'task_id': 'TASK-900', 'commit': COMMIT, 'sha': SHA, 'cut_log': b'x\n', 'policy_ref': 'p' * 40, 'lines': [b'x'],
            'contract': {}, 'loaded': {'changed_paths': ['a'], 'sources': {}, 'provenance': []}, 'payload': {'recorder': 'rec'}}
        payloads = [manifest_payload()] if payloads is None else payloads
        matched = payloads if matched is None else matched
        pin = pin if pin is not None else {'value': PIN, 'findings': []}
        files = FILES if files is None else files
        made = made if made is not None else {'refusal': None, 'ci_records': [], 'evidence': {'ci': CI}}
        given = given if given is not None else {'sha256': REVIEWS_SHA, 'records': [{'record_id': 'r1'}]}
        with contextlib.ExitStack() as stack:
            mocks = {
                'prepare': stack.enter_context(mock.patch.object(decision_replay, '_prepare_acceptance', return_value=prepared)),
                'events': stack.enter_context(mock.patch.object(evaluation, '_task_events', return_value=(0, 0, 0, 0, 0, payloads))),
                'matched': stack.enter_context(mock.patch.object(decision_replay, '_matched_manifests', return_value=matched)),
                'pin': stack.enter_context(mock.patch.object(evaluation_sources, 'pinned_governor', return_value=pin)),
                'ci': stack.enter_context(mock.patch.object(evaluate_command, '_ci',
                                                           return_value=([{'run': 1, 'log': 'x'}], files), side_effect=raises)),
                'inputs': stack.enter_context(mock.patch.object(eval_inputs, 'eval_inputs', return_value=made)),
                'reviews': stack.enter_context(mock.patch.object(evaluate_command, '_reviews', return_value=given)),
                'fresh': stack.enter_context(mock.patch.object(evaluate_command, '_fresh', return_value=list(fresh))),
            }
            found = texts.check_texts('repo', b'log\n', 3, PIN, COMMIT, None, ci_text, reviews_text)
        return found, mocks

    def test_texts_that_agree_with_the_log_give_no_finding(self):
        found, mocks = self.run_check()
        self.assertEqual(found, [])
        self.assertEqual(mocks['inputs'].call_args[0][6], [{'run': 1, 'log': 'x'}])
        self.assertEqual(mocks['inputs'].call_args[0][9], 'rec')
        self.assertEqual(mocks['pin'].call_args[0][0], ['x'])

    def test_a_finding_of_the_shared_preparation_is_returned_as_it_is(self):
        found, mocks = self.run_check(prepared=['log: line 2: bad'])
        self.assertEqual(found, ['log: line 2: bad'])
        mocks['ci'].assert_not_called()
        mocks['inputs'].assert_not_called()

    NO_MANIFEST = 'texts: no manifest record of the log that the CI replay accepts holds the SHA-256 of the saved CI files'

    def test_files_that_differ_from_the_manifests_give_a_finding(self):
        found, mocks = self.run_check(files=[{'name': 'run-1-1.log', 'sha256': '0' * 64}])
        self.assertEqual(found, [self.NO_MANIFEST])
        mocks['reviews'].assert_called_once()

    def test_a_pin_that_the_saved_logs_lack_or_print_differently_gives_a_finding(self):
        none = {'value': None, 'findings': [{'reason': 'pin', 'detail': 'log 1 has no pin line'}]}
        found, _ = self.run_check(pin=none)
        self.assertEqual(found, ['texts: pin: log 1 has no pin line'])
        found, _ = self.run_check(pin={'value': '0' * 64, 'findings': []})
        self.assertEqual(found, ['texts: the pin that the saved run logs print differs from the governor pin'])

    def test_a_refusal_of_the_inputs_gives_its_reason_and_detail(self):
        made = {'refusal': {'reason': 'ci', 'detail': 'ci_evidence refused'}, 'ci_records': [], 'evidence': None}
        found, mocks = self.run_check(made=made)
        self.assertEqual(found, ['texts: inputs: ci: ci_evidence refused'])
        mocks['reviews'].assert_not_called()

    def test_a_ci_record_that_the_log_does_not_hold_gives_a_finding(self):
        made = {'refusal': None, 'ci_records': [{'record_id': 'x'}], 'evidence': {'ci': CI}}
        found, _ = self.run_check(made=made)
        self.assertEqual(found, ['texts: 1 CI record(s) that the saved texts give are not in the log'])

    def test_a_ci_mapping_that_differs_from_the_manifests_gives_a_finding(self):
        made = {'refusal': None, 'ci_records': [], 'evidence': {'ci': dict(CI, head_sha='0' * 40)}}
        found, _ = self.run_check(made=made)
        self.assertEqual(found, ["texts: the CI mapping that the saved texts give differs from the manifest's ci"])

    def test_a_manifest_that_names_reviews_with_no_reviews_text_gives_a_finding(self):
        found, mocks = self.run_check(reviews_text=None)
        self.assertEqual(found, ['texts: the manifest names a reviews text and none was given'])
        mocks['reviews'].assert_not_called()

    def test_no_reviews_text_and_no_reviews_in_the_manifest_is_a_pass(self):
        payloads = [{'evidence_type': 'evaluation_manifest', 'commit': COMMIT,
                     'basis': [json.dumps({'files': FILES, 'ci': CI})]}]
        found, mocks = self.run_check(payloads=payloads, reviews_text=None)
        self.assertEqual(found, [])
        mocks['reviews'].assert_not_called()

    def test_a_reviews_text_with_another_sha_gives_a_finding(self):
        found, _ = self.run_check(given={'sha256': '0' * 64, 'records': []})
        self.assertEqual(found, ["texts: the SHA-256 of the reviews text differs from the manifest's reviews_sha256"])

    def test_a_review_record_that_the_log_does_not_hold_gives_a_finding(self):
        found, _ = self.run_check(fresh=[{'record_id': 'r1'}])
        self.assertEqual(found, ['texts: a review record that the reviews text gives is not in the log'])

    def test_a_reviews_text_given_with_no_reviews_sha_in_the_manifest_gives_a_finding(self):
        payloads = [{'evidence_type': 'evaluation_manifest', 'commit': COMMIT,
                     'basis': [json.dumps({'files': FILES, 'ci': CI})]}]
        found, _ = self.run_check(payloads=payloads)
        self.assertEqual(found, ["texts: the SHA-256 of the reviews text differs from the manifest's reviews_sha256"])

    def test_no_manifest_that_the_ci_replay_accepts_gives_a_finding(self):
        for what, matched in (('none', []), ('unreadable', [{'evidence_type': 'evaluation_manifest', 'basis': ['{']}])):
            with self.subTest(what):
                found, _ = self.run_check(matched=matched)
                self.assertEqual(found, [self.NO_MANIFEST])

    def test_a_manifest_that_the_replay_rejects_is_never_taken_even_if_it_holds_the_texts_hashes(self):
        found, mocks = self.run_check(payloads=[manifest_payload()], matched=[])
        self.assertEqual(found, [self.NO_MANIFEST])
        mocks['matched'].assert_called_once()

    def test_two_accepted_manifests_give_the_one_with_the_reviews_hash_that_was_asked_for(self):
        plain = manifest_payload(reviews_sha256=None)
        with_reviews = manifest_payload()
        found, _ = self.run_check(matched=[plain, with_reviews])
        self.assertEqual(found, [])
        found, _ = self.run_check(matched=[with_reviews, plain], reviews_text=None)
        self.assertEqual(found, [])
        found, _ = self.run_check(matched=[plain], reviews_text='r')
        self.assertEqual(found, ["texts: the SHA-256 of the reviews text differs from the manifest's reviews_sha256"])

    def test_a_refusal_with_findings_gives_those_findings_and_another_exception_gives_its_type(self):
        found, _ = self.run_check(raises=_Raises(['ci: run 1 does not have its three files']))
        self.assertEqual(found, ['ci: run 1 does not have its three files'])
        found, _ = self.run_check(raises=RuntimeError('x'))
        self.assertEqual(found, ['texts: the check raised RuntimeError'])

    def test_the_recorder_of_the_manifest_reaches_the_inputs_and_the_reviews(self):
        found, mocks = self.run_check(payloads=[manifest_payload(recorder='writer')])
        self.assertEqual(found, [])
        self.assertEqual(mocks['inputs'].call_args[0][9], 'writer')
        self.assertEqual(mocks['reviews'].call_args[0][4], 'writer')

    def test_the_first_manifest_in_log_order_that_holds_the_saved_files_gives_the_recorder(self):
        other = manifest_payload(recorder='other files', files=[])
        first = manifest_payload(recorder='first')
        second = manifest_payload(recorder='second')
        found, mocks = self.run_check(matched=[other, first, second])
        self.assertEqual(found, [])
        self.assertEqual(mocks['inputs'].call_args[0][9], 'first')

    def test_with_no_accepted_manifest_the_recorder_of_the_acceptance_record_is_used(self):
        found, mocks = self.run_check(matched=[])
        self.assertEqual(found, [self.NO_MANIFEST])
        self.assertEqual(mocks['inputs'].call_args[0][9], 'rec')


class TheRealSteps(unittest.TestCase):
    """TASK-260 (D-9736 C3): check_texts over a real saved CI text, a log whose CI records and manifest are made by the
    real functions (evaluate_command._ci, eval_inputs.eval_inputs, evaluation_intake.manifest) and the real reading of
    the log (evaluation._task_events). Only the shared preparation is replaced. The values below are stand-ins, not policy
    (the form of the fixture is that of tests/integration/test_writer_files.py, EvaluateCommandChainFiles)."""

    TASK = 'TASK-162'
    BASE = 'a' * 40
    COMMIT = '3' * 40
    CONTRACT_COMMIT = '4' * 40
    SHA = 'b' * 64
    NOW = datetime.datetime(2026, 11, 27, 12, 0, 0, tzinfo=datetime.timezone.utc)
    CHECKOUT = 'Fetch the pushed commit, its history and main (no third-party action, no token)'
    DETECT = 'G0 task detection (the contract commit on main)'
    MAPPED = [DETECT, 'G0 scope (V0)', 'G1 build', 'lint (pyflakes 4.0.3, pinned by version and hash)']
    SOURCES = {
        'intent_versions': {'SPEC-001': 'v2'},
        'owner_kept_rules': [{'id': 'OPS-002', 'match': ['docs/pre-genesis/measurement-protocol.md']}],
        'articles': [{'id': 'INV-002', 'scope': ['src/**'], 'evidence_required': ['ai_review']}],
        'default_profiles': {'medium': [{'dimension': 'functional', 'evidence_types': ['unit_test']}]},
        'requirement_profiles': [], 'evidence_comparison': {'weakens': False}, 'delegation': True,
        'auto_accept': {}, 'level_version': 'v1', 'ruleset_version': 'v1', 'policy_version': 'v2',
        'risk_rules': [{'match': ['src/**', 'tests/**'], 'class': 'medium'}]}
    CONTRACT = {'task': 'TASK-162', 'traces_to': ['SPEC-001'], 'risk': 'low', 'owner_kept_act': 'false',
                'input_state': {'base_commit': 'a' * 40},
                'verification_plan': [{'gate': 'G0', 'check': 'scope'}, {'gate': 'G1', 'check': 'build'},
                                     {'gate': 'G2', 'check': 'lint'}],
                'autonomy': {'max_level': 'L1', 'budgets': {'retries': '1'}}}

    GOVERNOR = PIN

    def files(self, pin=None, job='checks'):
        """The saved CI files of one run. The log prints the governor pin line (evaluation_sources._PIN_MESSAGE) unless pin is
        False, a pin other than the governor's when pin is given, and its lines are of the job named."""
        stamp = '2026-11-26T00:00:00.0000000Z'
        lines = [(self.CHECKOUT, '  SHA: ' + self.COMMIT)]
        if pin is not False:
            lines.append((self.CHECKOUT, '  AIEOS_PINNED_GOVERNOR: ' + (self.GOVERNOR if pin is None else pin)))
        lines += [(self.DETECT, '##[endgroup]'),
                  (self.DETECT, 'G0 detect: task %s contract commit %s base %s' % (self.TASK, self.CONTRACT_COMMIT, self.BASE)),
                  (self.DETECT, 'G0 contract sha256 ' + self.SHA)]
        log = ''.join('%s\t%s\t%s %s\n' % (job, step, stamp, message) for step, message in lines)
        api = {'id': 100, 'run_attempt': 1, 'head_sha': self.COMMIT, 'event': 'push',
               'head_branch': 'task/' + self.TASK, 'status': 'completed', 'conclusion': 'success',
               'path': '.github/workflows/aieos-checks.yml'}
        steps = [{'name': name, 'conclusion': 'success'} for name in [self.CHECKOUT] + self.MAPPED]
        view = {'databaseId': 100, 'attempt': 1, 'headSha': self.COMMIT, 'event': 'push',
                'headBranch': 'task/' + self.TASK, 'status': 'completed', 'conclusion': 'success',
                'jobs': [{'steps': steps}]}
        return {'run-100-1.api.json': json.dumps(api), 'run-100-1.view.json': json.dumps(view), 'run-100-1.log': log}

    def append(self, log, kind, payload, event_id, **more):
        r = eventlog.append(log, kind, payload, event_id, self.NOW, task_id=self.TASK, **more)
        self.assertEqual(r.result, 'appended', (r.result, r.findings))
        return log + r.line

    PROVENANCE = [{'contract': SHA, 'commit': COMMIT}]

    def build(self, files, with_ci_records=True, manifests=({},)):
        """(the saved CI text, the log) made from files by the real steps; the log holds the CI records unless asked not, and
        one manifest record for each entry of manifests (the keys provenance and reviews_sha256 of an entry change that one)."""
        text = json.dumps(files)
        runs, listed = evaluate_command._ci(text, self.TASK, self.COMMIT)
        made = eval_inputs.eval_inputs(self.TASK, self.COMMIT, self.BASE, dict(self.CONTRACT), self.SHA, ['src/x.py'],
                                       runs, dict(self.SOURCES), [], 'rec')
        self.assertIsNone(made['refusal'])
        self.assertTrue(made['ci_records'])
        held = []
        for entry in manifests:
            more = {'reviews_sha256': entry['reviews_sha256']} if 'reviews_sha256' in entry else {}
            manifest = evaluation_intake.manifest(self.TASK, self.COMMIT, self.BASE, self.SHA,
                                                  entry.get('provenance', self.PROVENANCE), made['evidence']['ci'],
                                                  listed, 'rec', **more)
            self.assertEqual(manifest['result'], 'present', manifest['findings'])
            held.append(manifest['record'])
        log = self.append(b'', 'task.approved', {'contract_version': 'v1', 'contract_hash': self.SHA,
                                                 'approval_record': 'rec-a'}, 'a1')
        lease = {'task_id': self.TASK, 'fencing_token': {'epoch': 'e0', 'counter': 1},
                 'expires_at': self.NOW + datetime.timedelta(hours=1)}
        log = self.append(log, 'task.submitted', {'commit': self.COMMIT, 'compensating': False}, 's1',
                          fencing_token={'epoch': 'e0', 'counter': 1}, lease=lease)
        for record in (list(made['ci_records']) if with_ci_records else []) + held:
            log = self.append(log, 'record.added', record, evaluate_command._event_id(self.TASK, record['record_id']))
        return text, log

    def check(self, text, log, recorder='rec'):
        """check_texts with only the shared preparation replaced; the manifest selection is the real one, over the log's
        lines up to the end (the index of the line that a real acceptance record would have). recorder is that of the
        acceptance record; the logged CI and manifest records of build have 'rec'."""
        prepared = {'task_id': self.TASK, 'commit': self.COMMIT, 'sha': self.SHA, 'cut_log': log, 'policy_ref': self.BASE,
                    'contract': dict(self.CONTRACT), 'payload': {'recorder': recorder}, 'lines': log.split(b'\n'),
                    'loaded': {'changed_paths': ['src/x.py'], 'sources': dict(self.SOURCES), 'provenance': self.PROVENANCE}}
        with mock.patch.object(decision_replay, '_prepare_acceptance', return_value=prepared):
            return texts.check_texts('repo', log, log.count(b'\n'), self.GOVERNOR, self.COMMIT, None, text, None)

    def test_the_texts_that_made_the_records_give_no_finding(self):
        text, log = self.build(self.files())
        self.assertEqual(self.check(text, log), [])

    def test_one_changed_byte_of_a_saved_ci_file_gives_a_finding(self):
        text, log = self.build(self.files())
        changed = self.files()
        changed['run-100-1.api.json'] = changed['run-100-1.api.json'].replace('"id": 100', '"id":  100')
        self.assertEqual(self.check(json.dumps(changed), log),
                         ['texts: no manifest record of the log that the CI replay accepts holds the SHA-256 of the saved CI files'])

    def test_an_acceptance_record_with_another_recorder_than_the_logged_records_gives_no_finding(self):
        text, log = self.build(self.files())
        self.assertEqual(self.check(text, log, recorder='the governor module'), [])

    def test_with_another_recorder_a_changed_saved_file_gives_the_manifest_finding_and_no_conflict(self):
        text, log = self.build(self.files())
        changed = self.files()
        changed['run-100-1.api.json'] = changed['run-100-1.api.json'].replace('"id": 100', '"id":  100')
        self.assertEqual(self.check(json.dumps(changed), log, recorder='the governor module'),
                         ['texts: no manifest record of the log that the CI replay accepts holds the SHA-256 of the saved CI files'])

    def test_a_saved_ci_text_that_read_ci_data_refuses_gives_its_findings(self):
        text, log = self.build(self.files())
        changed = self.files()
        del changed['run-100-1.view.json']
        found = self.check(json.dumps(changed), log)
        with self.assertRaises(Exception) as refused:
            evaluate_command._ci(json.dumps(changed), self.TASK, self.COMMIT)
        wanted = [f for f in refused.exception.findings if isinstance(f, str)]
        self.assertTrue(wanted)
        self.assertEqual(found, wanted)

    def test_a_log_without_the_pin_line_or_with_another_pin_gives_a_finding(self):
        text, log = self.build(self.files(pin=False))
        self.assertEqual(self.check(text, log), ['texts: pin: log 1 has no pin line'])
        text, log = self.build(self.files(pin='f' * 64))
        self.assertEqual(self.check(text, log), ['texts: the pin that the saved run logs print differs from the governor pin'])

    def test_a_saved_log_without_a_line_of_the_job_gives_the_findings_of_read_ci_data(self):
        """The real read of the CI data refuses such a log before the pin is read, so its findings are the result."""
        text, log = self.build(self.files())
        other = json.dumps(self.files(job='other'))
        found = self.check(other, log)
        with self.assertRaises(Exception) as refused:
            evaluate_command._ci(other, self.TASK, self.COMMIT)
        wanted = [f for f in refused.exception.findings if isinstance(f, str)]
        self.assertTrue(wanted)
        self.assertEqual(found, wanted)

    def test_a_manifest_that_the_ci_replay_rejects_is_not_taken(self):
        """Its provenance entry holds a key that the replay's provenance does not (the replay compares the provenance and skips
        the manifest); it holds the texts' hashes, and no other manifest is in the log."""
        other = [{'contract': self.SHA, 'commit': self.COMMIT, 'extra': 'x'}]
        text, log = self.build(self.files(), manifests=({'provenance': other},))
        self.assertEqual(self.check(text, log),
                         ['texts: no manifest record of the log that the CI replay accepts holds the SHA-256 of the saved CI files'])

    def test_two_manifests_for_one_commit_are_no_finding_when_the_replay_accepts_them(self):
        from aieos_bootstrap import ci_evidence
        text, log = self.build(self.files(), manifests=({'reviews_sha256': 'f' * 64}, {}))
        matched = decision_replay._matched_manifests(log.split(b'\n'), log.count(b'\n'), self.TASK, self.COMMIT, self.BASE, self.SHA,
                                                     self.PROVENANCE, self.GOVERNOR, evaluation_sources.parse_json,
                                                     evaluation_intake.manifest, ci_evidence, evaluate_command._event_id)
        self.assertEqual(len(matched), 2)  # the real selection of the CI replay accepts both, so the test cannot pass by skipping one
        self.assertEqual(self.check(text, log), [])

    def test_a_log_that_lacks_a_ci_record_gives_a_finding(self):
        text, log = self.build(self.files(), with_ci_records=False)
        found = self.check(text, log)
        self.assertEqual(len(found), 1, found)
        self.assertTrue(found[0].startswith('texts: ') and 'not in the log' in found[0], found)


class TheModule(unittest.TestCase):
    def test_the_caps_are_those_of_the_evaluate_command(self):
        self.assertEqual(texts.STDIN_CAP, cli.STDIN_CAP)
        self.assertEqual(texts.REVIEWS_CAP, cli.REVIEWS_CAP)

    def test_the_module_opens_no_file_and_reaches_no_network_or_fetch(self):
        text = pathlib.Path(texts.__file__).read_text(encoding='utf-8')
        code = '\n'.join(line for line in text.split('\n') if not line.lstrip().startswith('#'))
        body = code.split('"""', 2)[2]  # the text after the module docstring
        for forbidden in ('open(', 'ci_read', 'socket', 'urllib', 'http', 'subprocess', 'importlib', 'write_', '.write('):
            with self.subTest(forbidden):
                self.assertNotIn(forbidden, body)

    def test_the_safe_path_guard_reads_the_flag_without_failing_on_an_old_python(self):
        class Flags:
            safe_path = True
        self.assertTrue(texts._safe_path_ok(Flags()))
        Flags.safe_path = False
        self.assertFalse(texts._safe_path_ok(Flags()))
        self.assertFalse(texts._safe_path_ok(object()))
        self.assertFalse(texts._safe_path_ok(None))

    def test_the_guard_stands_before_the_modules_other_imports_and_the_docstring_gives_b_and_p(self):
        text = pathlib.Path(texts.__file__).read_bytes().decode('utf-8')
        guard = text.index("if __name__ == '__main__' and not _safe_path_ok(sys.flags):")
        for needle in ('import json', 'import os', 'import pathlib', 'import aieos_bootstrap', 'from aieos_bootstrap import'):
            self.assertLess(guard, text.index('\n' + needle), needle)
        self.assertIn('python -B -P -m aieos_bootstrap.decision_replay_texts', text)

    def test_the_shared_preparation_is_the_one_that_the_ci_replay_uses(self):
        self.assertTrue(callable(decision_replay._prepare_acceptance))
        with mock.patch.object(decision_replay, '_prepare_acceptance', return_value=['stop']) as prepare:
            self.assertEqual(decision_replay._replay_acceptance('r', b'l\n', 1, PIN, COMMIT, None), ['stop'])
        prepare.assert_called_once()


class TheEntry(unittest.TestCase):
    ENGINE_TEXT = 'engine text'
    LOG = (json.dumps({'type': 'record.added', 'event_id': 'r1'}) + '\n'
           + json.dumps({'type': 'decision.acceptance', 'event_id': 'e1'}) + '\n')

    def call(self, argv, stdin_text='{}', log=None, findings=(), engine_ok=True, log_findings=(), form=()):
        """main with the git and engine steps replaced; log_findings are the (line, text) pairs of records.check_log and form
        the texts of decision_replay._form_findings for every event file that the entry reads."""
        stdin = mock.Mock()
        stdin.buffer = io.BytesIO(stdin_text.encode('utf-8'))
        lines = []
        engine_pin = decision_replay._sha(self.ENGINE_TEXT)
        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch.object(records, 'check_log',
                                                  return_value=mock.Mock(findings=lambda: list(log_findings))))
            stack.enter_context(mock.patch.object(decision_replay, '_form_findings', return_value=list(form)))
            stack.enter_context(mock.patch.object(gitread, 'form_error', return_value=None))
            stack.enter_context(mock.patch.object(decision_replay, 'engine_file_matches', return_value=engine_ok))
            stack.enter_context(mock.patch.object(decision_replay, '_tree_findings', return_value=('h' * 40, [])))
            stack.enter_context(mock.patch.object(decision_replay, '_default_engine_text', return_value=(self.ENGINE_TEXT, None)))
            stack.enter_context(mock.patch.object(base_files, 'list_paths', return_value=(['.aieos/events.jsonl'], None)))
            stack.enter_context(mock.patch.object(base_files, 'read_file',
                                                  return_value=({'text': self.LOG if log is None else log}, None)))
            check = stack.enter_context(mock.patch.object(texts, 'check_texts', return_value=list(findings)))
            code = texts.main([a.replace('ENGINE', engine_pin) for a in argv], stdin=stdin, read=object(), out=lines.append)
        return code, lines, check

    def test_the_named_line_is_checked_and_a_pass_prints_texts_ok(self):
        code, lines, check = self.call(['repo', '--governor-pin', PIN, '--event-id', 'e1', 'ENGINE'])
        self.assertEqual(code, 0, lines)
        self.assertIn('TEXTS OK e1', lines)
        self.assertEqual(check.call_args[0][2], 1)
        self.assertEqual(check.call_args[0][3], PIN)
        self.assertEqual(check.call_args[0][6], '{}')
        self.assertIsNone(check.call_args[0][7])

    def test_a_finding_gives_a_fail_line_and_exit_one(self):
        code, lines, _ = self.call(['repo', '--governor-pin', PIN, '--event-id', 'e1', 'ENGINE'], findings=['texts: x'])
        self.assertEqual(code, 1)
        self.assertIn('FAIL: texts: x', lines)
        self.assertNotIn('TEXTS OK e1', lines)

    def test_an_event_id_that_names_no_line_or_two_lines_fails(self):
        for what, log in (('none', self.LOG), ('two', self.LOG + self.LOG)):
            with self.subTest(what):
                code, lines, check = self.call(['repo', '--governor-pin', PIN, '--event-id',
                                                'e9' if what == 'none' else 'e1', 'ENGINE'], log=log)
                self.assertEqual(code, 1)
                check.assert_not_called()

    def test_the_engine_gate_refuses_an_engine_that_is_not_accepted(self):
        code, lines, check = self.call(['repo', '--governor-pin', PIN, '--event-id', 'e1', '0' * 64])
        self.assertEqual(code, 1)
        check.assert_not_called()
        code, lines, check = self.call(['repo', '--governor-pin', PIN, '--event-id', 'e1', 'ENGINE'], engine_ok=False)
        self.assertEqual(code, 1)
        check.assert_not_called()

    def test_a_log_finding_or_a_form_finding_of_an_event_file_fails_before_the_check(self):
        argv = ['repo', '--governor-pin', PIN, '--event-id', 'e1', 'ENGINE']
        code, lines, check = self.call(argv, log_findings=[(3, 'a bad line')])
        self.assertEqual(code, 1)
        self.assertIn('FAIL: .aieos/events.jsonl: log: line 3: a bad line', lines)
        check.assert_not_called()
        code, lines, check = self.call(argv, form=['line 2 is not in the canonical form'])
        self.assertEqual(code, 1)
        self.assertIn('FAIL: .aieos/events.jsonl: line 2 is not in the canonical form', lines)
        check.assert_not_called()

    def test_the_usage_line_is_a_fail_line(self):
        code, lines, check = self.call([])
        self.assertEqual(code, 1)
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith('FAIL: usage: decision_replay_texts'), lines)
        check.assert_not_called()

    def test_wrong_arguments_fail_before_anything_is_read(self):
        for argv in ([], ['repo'], ['repo', '--governor-pin', PIN], ['repo', '--event-id', 'e1'],
                     ['repo', '--governor-pin', 'zz', '--event-id', 'e1'],
                     ['repo', '--governor-pin', PIN, '--event-id', 'e1', '--reviews'],
                     ['repo', '--governor-pin', PIN, '--event-id', 'e1', 'not-hex']):
            with self.subTest(argv):
                code, lines, check = self.call(argv)
                self.assertEqual(code, 1)
                check.assert_not_called()

    def test_standard_input_over_the_cap_fails(self):
        with mock.patch.object(texts, 'STDIN_CAP', 3):
            code, lines, check = self.call(['repo', '--governor-pin', PIN, '--event-id', 'e1', 'ENGINE'], stdin_text='abcd')
        self.assertEqual(code, 1)
        self.assertIn('FAIL: standard input gave no UTF-8 bytes within the cap', lines)
        check.assert_not_called()

    def test_a_reviews_file_is_read_by_path_under_its_cap(self):
        paths = []

        def read_bytes(path):
            paths.append(path.as_posix())
            return b'[]'

        argv = ['repo', '--governor-pin', PIN, '--event-id', 'e1', '--reviews', 'r/reviews.json', 'ENGINE']
        with mock.patch.object(pathlib.Path, 'read_bytes', read_bytes):
            code, lines, check = self.call(argv)
            self.assertEqual(code, 0, lines)
            self.assertEqual(check.call_args[0][7], '[]')
            self.assertEqual(paths, ['r/reviews.json'])
            with mock.patch.object(texts, 'REVIEWS_CAP', 1):
                code, lines, check = self.call(argv)
        self.assertEqual(code, 1)
        self.assertIn('FAIL: the reviews file gave no UTF-8 bytes within the cap', lines)
        check.assert_not_called()

    def test_the_entry_never_raises(self):
        with mock.patch.object(gitread, 'form_error', side_effect=RuntimeError('x')):
            lines = []
            code = texts.main(['repo', '--governor-pin', PIN, '--event-id', 'e1'], stdin=mock.Mock(buffer=io.BytesIO(b'{}')),
                              out=lines.append)
        self.assertEqual(code, 1)
        self.assertEqual(lines, ['FAIL: the entry stopped: RuntimeError'])


if __name__ == '__main__':
    unittest.main()
