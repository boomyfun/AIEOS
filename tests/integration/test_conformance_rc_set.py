"""Integration test of the Resume Check fixtures of TASK-005 (docs/specs/conformance-files.md revision 4, sections 2, 3,
7 and 9; docs/tasks/TASK-005.yaml AC6 and AC8): the 11 files end to end against the bound scenario file and the set
file, the set file's freeze records, and the modules allowed to name the folder.

Limits (TASK-010): the name check sees only .py files under src/ and tests/ that hold the folder's name literally; a
module that reaches the fixtures through another module, or a file of another kind, is not seen.

Files are read as bytes with pathlib; no fixture or set module is ever imported or executed.
"""
import ast
import hashlib
import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCENARIO_FILE = 'docs/pre-genesis/conformance-scenarios-initial.md'
SET_FILE = 'tests/conformance/set.py'
SET_FREEZE_RECORDS = 'docs/records/TASK-002.jsonl'
# TASK-014: the set file with the 11 entries is frozen by its own record, given before TASK-014's first commit
# (conformance-files.md section 7, revision 5); TASK-002's freeze of the earlier set file stays.
SET_FREEZE_RECORDS_14 = 'docs/records/TASK-014.jsonl'
# TASK-020: the set file with RISK-01's entry is frozen by its own record, given before TASK-020's first commit
# (section 7, revision 5; DM F35); TASK-014's freeze of the set file it replaces stays (DM F31).
SET_FREEZE_RECORDS_20 = 'docs/records/TASK-020.jsonl'
# TASK-040: the set file naming RISK-01's next fixture version is frozen by its own record, given before TASK-040's
# first commit (section 7, revisions 5 and 8; DM F44); TASK-020's freeze of the set file it replaces stays (DM F35).
SET_FREEZE_RECORDS_40 = 'docs/records/TASK-040.jsonl'
# TASK-059: the set file naming ADV-02's fixture is frozen by its own record, given before TASK-059's first commit
# (section 7, revision 5; DM F52); TASK-040's freeze of the set file it replaces stays (DM F44).
SET_FREEZE_RECORDS_59 = 'docs/records/TASK-059.jsonl'
# TASK-099: the set file naming RISK-01's next fixture version is frozen by its own record, given before TASK-099's
# first commit (section 7, revisions 5 and 8; DM F70); TASK-059's freeze of the set file it replaces stays (DM F52).
SET_FREEZE_RECORDS_99 = 'docs/records/TASK-099.jsonl'
REPLACED_SET_SHA256_59 = 'd237d5dcded3fd9fa5bdacd68b098d5818a5d12d0acfa918fd29141e699d7506'
REPLACED_SET_SHA256_40 = 'e37f16392a74ce5a2836791743ff232be0d0f58c6f3ce5b88b8bf19b989afad9'
REPLACED_SET_SHA256_20 = '2d952987089977fca6e62699393ccce7b047674f34053a0f0ae68602c3498b3b'
REPLACED_SET_SHA256 = 'f1c01c75f3e018ee2d1430337a848535a1fb97742ded45602316c7bce9bcfbc9'
EARLIER_SET_SHA256 = '158323324f2803bceee870403bc6c0e297c407fbe50902d60bec90624cc95208'
FIXTURE_DIR = 'tests/conformance/fixtures_rc'
M2_FIXTURE_DIR = 'tests/conformance/fixtures'
FIRST, LAST = b"DATA = r'''", b"'''\n"
# TASK-005's own three test modules (its AC6); each reads the fixtures, so each has to name their folder.
OWN = ('tests/unit/test_conformance_rc_files.py', 'tests/integration/test_conformance_rc_set.py',
       'tests/property/test_conformance_rc_properties.py')
# TASK-010: the other modules that may name the folder, each by name: under src/ only the conformance runner, which
# section 9 of the conformance files document names; under tests/ the three new test modules of TASK-006.
# TASK-014: the set file, whose entries name the folder as data, and the three set-test modules of TASK-002.
OTHERS = ('src/aieos_bootstrap/conformance.py', 'tests/unit/test_runner_rc.py',
          'tests/integration/test_runner_rc_run.py', 'tests/property/test_runner_rc_properties.py',
          'tests/conformance/set.py', 'tests/unit/test_conformance_files.py',
          'tests/property/test_conformance_properties.py', 'tests/integration/test_conformance_set.py',
          'tests/unit/test_export_fixtures.py', 'tests/unit/test_export_reference.py')
# TASK-174: the three modules of OTHERS that are allowed as TASK-006's.
TASK_006_MODULES = ('tests/unit/test_runner_rc.py', 'tests/integration/test_runner_rc_run.py',
                    'tests/property/test_runner_rc_properties.py')
# TASK-181 AC2 (DEF-0027 R3-2): the sha256 of three files that TASK-005's tests read from the tree, as they stand at
# TASK-181's base commit; the scenario file's value is the one TASK-005's intent_versions names. A change of one of the
# three fails the test on purpose and is made with a new pin under its own task.
PINNED = {
    SCENARIO_FILE: '6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d',
    SET_FILE: 'f3297aec6d9ba78df02c7e335cb64e26dd43ee5583b94f8ba45ac9bdaaa5e5ec',
    SET_FREEZE_RECORDS: 'a7c49e1f14981b24a0debc1fc234fd7e7b077edf1b4dfc5c4d8878248b7af4ca',
}
# DEF-0047 F7: the sha256 of the one line of TASK-014's records that holds the freeze of the set file TASK-020 replaced.
FREEZE_LINE_14_SHA256 = 'f391fc59109d701c0f0fcc57a5b2a9888d4e58600ccb8dc3a264624471169c73'


def read(path):
    return (ROOT / path).read_bytes()


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def unwrap(data):
    """The JSON value between the two fixed parts (section 2); the unit module checks the canonical form."""
    if not data.startswith(FIRST) or not data.endswith(LAST):
        raise ValueError('the file does not start with the first part and end with the last part')
    return json.loads(data[len(FIRST):len(data) - len(LAST)].decode('utf-8'))


def rc_rows():
    rows = {}
    for line in read(SCENARIO_FILE).decode('utf-8').split('\n'):
        m = re.match(r'^\| (RC-[0-9]+) \| ', line)
        if m:
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            rows[m.group(1)] = (sha256(line.encode('utf-8')), cells[4])
    return rows


def module_path(sid):
    return FIXTURE_DIR + '/' + sid.lower().replace('-', '_') + '.py'


def differing(contents):
    """The pinned paths whose given bytes do not have the pinned sha256, sorted."""
    return sorted(p for p, digest in PINNED.items() if sha256(contents[p]) != digest)


def not_allowed(paths):
    """The given repository paths that are not allowed to name the folder (OWN and OTHERS, by name), sorted."""
    return sorted(p for p in paths if p not in OWN + OTHERS)


class RcSetTest(unittest.TestCase):

    def test_the_folder_holds_exactly_the_eleven_files(self):
        rows = rc_rows()
        self.assertEqual(len(rows), 11)
        names = sorted(p.name for p in (ROOT / FIXTURE_DIR).iterdir() if p.is_file())
        self.assertEqual(names, sorted(module_path(s).rsplit('/', 1)[1] for s in rows))

    def test_the_files_read_from_the_tree_have_their_pinned_hashes(self):
        """TASK-181 AC2 (DEF-0027 R3-2): the scenario file, the set file and TASK-002's records have the pinned sha256,
        and an altered copy of any one of them, built in memory, does not."""
        contents = {p: read(p) for p in PINNED}
        self.assertEqual(len(contents), 3)
        self.assertEqual(differing(contents), [])
        for path in PINNED:
            altered = dict(contents, **{path: contents[path] + b' '})
            self.assertEqual(differing(altered), [path])

    def test_each_file_names_its_bound_row_and_expects_its_cell(self):
        for sid, (row_hash, cell) in rc_rows().items():
            value = unwrap(read(module_path(sid)))
            self.assertEqual((value['scenario'], value['row_hash']), (sid, row_hash), sid)
            self.assertEqual(len(value['cases']), 1, sid)
            self.assertEqual(value['cases'][0]['expected'], {'decision': [cell], 'not_fixed': []}, sid)
            self.assertEqual(value['cases'][0]['when'], 'resume', sid)

    def test_the_replaced_freeze_record_is_unchanged(self):
        """DEF-0047 F7 (TASK-020 AC4): TASK-014's freeze record of the replaced set file still exists unchanged: its one
        line has the pinned sha256 (the records are append-only, so the line does not change)."""
        lines = [line for line in read(SET_FREEZE_RECORDS_14).split(b'\n')
                 if b'"record_id": "TASK-014-freeze-set"' in line]
        self.assertEqual([sha256(line) for line in lines], [FREEZE_LINE_14_SHA256])

    def test_the_set_file_is_bound_by_its_freeze_records(self):
        """TASK-099 AC4 (in place of TASK-059 AC4, which was in place of TASK-040 AC4, TASK-020 AC4 and TASK-014 AC4): the
        set file is bound by exactly one freeze approval of TASK-099, TASK-059's freeze of the set file it replaces is
        still recorded, and so are TASK-040's, TASK-020's, TASK-014's and TASK-002's freezes of the earlier set files."""
        digest = sha256(read(SET_FILE))
        bound = []
        for line in read(SET_FREEZE_RECORDS_99).decode('utf-8').split('\n'):
            if line:
                rec = json.loads(line)
                if rec.get('fact_kind') == 'authority' and rec.get('approval_binding') == {'kind': 'change_request', 'hash': digest}:
                    bound.append(rec['record_id'])
        self.assertEqual(bound, ['TASK-099-freeze-set'], 'the set file is bound by exactly one freeze approval of TASK-099')
        replaced_59 = []
        for line in read(SET_FREEZE_RECORDS_59).decode('utf-8').split('\n'):
            if line:
                rec = json.loads(line)
                if rec.get('fact_kind') == 'authority' and rec.get('approval_binding') == {'kind': 'change_request', 'hash': REPLACED_SET_SHA256_59}:
                    replaced_59.append(rec['record_id'])
        self.assertEqual(replaced_59, ['TASK-059-freeze-set'])
        replaced_40 = []
        for line in read(SET_FREEZE_RECORDS_40).decode('utf-8').split('\n'):
            if line:
                rec = json.loads(line)
                if rec.get('fact_kind') == 'authority' and rec.get('approval_binding') == {'kind': 'change_request', 'hash': REPLACED_SET_SHA256_40}:
                    replaced_40.append(rec['record_id'])
        self.assertEqual(replaced_40, ['TASK-040-freeze-set'])
        replaced_20 = []
        for line in read(SET_FREEZE_RECORDS_20).decode('utf-8').split('\n'):
            if line:
                rec = json.loads(line)
                if rec.get('fact_kind') == 'authority' and rec.get('approval_binding') == {'kind': 'change_request', 'hash': REPLACED_SET_SHA256_20}:
                    replaced_20.append(rec['record_id'])
        self.assertEqual(replaced_20, ['TASK-020-freeze-set'])
        replaced = []
        for line in read(SET_FREEZE_RECORDS_14).decode('utf-8').split('\n'):
            if line:
                rec = json.loads(line)
                if rec.get('fact_kind') == 'authority' and rec.get('approval_binding') == {'kind': 'change_request', 'hash': REPLACED_SET_SHA256}:
                    replaced.append(rec['record_id'])
        self.assertEqual(replaced, ['TASK-014-freeze-set'])
        earlier = []
        for line in read(SET_FREEZE_RECORDS).decode('utf-8').split('\n'):
            if line:
                rec = json.loads(line)
                if rec.get('fact_kind') == 'authority' and rec.get('approval_binding') == {'kind': 'change_request', 'hash': EARLIER_SET_SHA256}:
                    earlier.append(rec['record_id'])
        self.assertEqual(earlier, ['TASK-002-freeze-set'])

    def test_the_set_names_each_resume_check_fixture(self):
        value = unwrap(read(SET_FILE))
        rc = [e for e in value['scenarios'] if e['capability'] == 'Resume Check']
        self.assertEqual(sorted(e['id'] for e in rc), sorted(rc_rows()))
        # TASK-014 AC4: each of the 11 entries names exactly its frozen file, and no other entry names that folder
        for e in rc:
            self.assertEqual(e['fixture'], {'path': module_path(e['id']), 'sha256': sha256(read(module_path(e['id'])))}, e['id'])
        self.assertEqual(sorted(e['id'] for e in value['scenarios']
                                if e['fixture'] and e['fixture']['path'].startswith(FIXTURE_DIR + '/')), sorted(rc_rows()))

    def test_no_resume_check_file_in_the_m2_folder(self):
        self.assertEqual([p.name for p in (ROOT / M2_FIXTURE_DIR).iterdir() if p.name.startswith('rc_')], [])

    def test_no_sub_folder_here_and_no_resume_check_scenario_in_the_m2_folder(self):
        """The folder holds no sub-folder (a __pycache__ aside), and no .py file of the earlier folder holds a Resume Check scenario."""
        self.assertEqual([p.name for p in (ROOT / FIXTURE_DIR).iterdir() if p.is_dir() and p.name != '__pycache__'], [])
        scenarios = [unwrap(read(M2_FIXTURE_DIR + '/' + p.name))['scenario'] for p in (ROOT / M2_FIXTURE_DIR).iterdir()
                     if p.is_file() and p.name.endswith('.py')]
        self.assertEqual([s for s in scenarios if s.startswith('RC-')], [])

    def test_only_this_task_s_modules_name_the_folder(self):
        name = FIXTURE_DIR.rsplit('/', 1)[1].encode('ascii')
        found = sorted(p.relative_to(ROOT).as_posix() for d in ('src', 'tests') for p in (ROOT / d).rglob('*.py')
                       if name in p.read_bytes())
        self.assertEqual(not_allowed(found), [])
        self.assertEqual(sorted(set(OWN) - set(found)), [], 'an own module does not name the folder')
        self.assertTrue(set(OWN) <= set(found))

    def test_a_module_that_is_not_allowed_is_named(self):
        other_src = 'src/aieos_bootstrap/resume_check.py'
        unnamed_test = 'tests/unit/test_not_named_in_the_contract.py'
        self.assertEqual(not_allowed(list(OWN + OTHERS) + [other_src]), [other_src])
        self.assertEqual(not_allowed(list(OWN + OTHERS) + [unnamed_test]), [unnamed_test])

    def test_the_allowed_modules_are_all_allowed(self):
        self.assertEqual(not_allowed(OWN + OTHERS), [])

    def test_the_allowed_task_006_modules_name_task_006(self):
        """TASK-174 AC5 (DEF-0028 R3-4): each of the three TASK-006 modules is in OTHERS and names TASK-006 in its module
        docstring; the modules are read and none is changed."""
        self.assertEqual(len(TASK_006_MODULES), 3)
        for path in TASK_006_MODULES:
            with self.subTest(path=path):
                self.assertIn(path, OTHERS)
                self.assertIn('TASK-006', ast.get_docstring(ast.parse(read(path).decode('utf-8'))) or '')

    def test_the_list_is_sorted_and_an_allowed_name_in_another_folder_is_not_allowed(self):
        """not_allowed returns its paths sorted, and a file name that is allowed in one folder is not allowed in another."""
        self.assertEqual(not_allowed(['tests/unit/z.py', 'src/a.py']), ['src/a.py', 'tests/unit/z.py'])
        self.assertEqual(not_allowed(['tests/integration/test_conformance_rc_files.py']),
                         ['tests/integration/test_conformance_rc_files.py'])


if __name__ == '__main__':
    unittest.main()
