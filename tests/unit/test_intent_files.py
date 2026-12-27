"""TASK-356: intent_files reads a requirement, a specification and an ADR by their ids (specification 2 section 10a)."""
import unittest

from aieos_bootstrap import context_compiler, intent_files, writer

BASE = writer.STATE_DIR + '/intent/'
REQ = '---\nid: REQ-1\nversion: v2\ntitle: A rule\nevidence_profile:\n  security: [human_security_review]\n---\nText.\n'
SPEC = '---\nid: SPEC-1.2\nversion: v1\ntitle: Detail\ntraces_to: [REQ-1]\n---\nAC.\n'
ADR = '---\nid: ADR-3\nversion: v4\ntitle: A choice\n---\nBecause.\n'
FILES = {BASE + 'requirements/REQ-1.md': REQ, BASE + 'specs/SPEC-1.2.md': SPEC, BASE + 'decisions/ADR-3.md': ADR}


class Missing(Exception):
    pass


def reader(files, seen=None):
    def read_text(path):
        if seen is not None:
            seen.append(path)
        if path not in files:
            raise Missing(path)
        return files[path]
    return read_text


def named(files, seen=None):
    """The reader of version_of over a dict of files."""
    def read_text(path):
        if seen is not None:
            seen.append(path)
        return (files[path], None) if path in files else (None, path + ' is missing')
    return read_text


def contract(traces, versions=None):
    out = {'traces_to': list(traces)}
    if versions is not None:
        out['input_state'] = {'intent_versions': versions}
    return out


class VersionOf(unittest.TestCase):
    def test_the_version_or_one_finding(self):
        """TASK-357 AC5: version_of gives (version, None) for a file in form and (None, one finding) for a file that
        section 10a refuses; the finding does not end " is missing", which is how an absent file is told apart."""
        self.assertEqual(intent_files.version_of('REQ-1', REQ, named(FILES)), ('v2', None))
        self.assertEqual(intent_files.version_of('SPEC-1.2', SPEC, named(FILES)), ('v1', None))
        self.assertEqual(intent_files.version_of('ADR-3', ADR, named(FILES)), ('v4', None))
        for ident, text in (('REQ-1', ''), ('REQ-2', REQ), ('REQ-1', REQ.replace('v2', '2')), ('ADR-3', REQ),
                            ('REQ-1', REQ.replace('title: A rule', 'title: A rule\nx is missing'))):
            version, finding = intent_files.version_of(ident, text, named(FILES))
            self.assertIsNone(version, (ident, text))
            self.assertTrue(finding.startswith(intent_files.path_of(ident) + ': '), finding)
            self.assertFalse(finding.endswith(' is missing'), finding)


class VersionOfASpecification(unittest.TestCase):
    SPEC = SPEC.replace('[REQ-1]', '[REQ-1, REQ-2]')
    PATHS = [BASE + 'requirements/REQ-1.md', BASE + 'requirements/REQ-2.md']
    GOOD = {PATHS[0]: REQ, PATHS[1]: REQ.replace('id: REQ-1', 'id: REQ-2')}

    def test_each_requirement_it_names_is_read_and_checked(self):
        """TASK-357 AC5: a specification has a version only when every requirement it names is read and
        is not refused; the finding never ends " is missing"."""
        seen = []
        self.assertEqual(intent_files.version_of('SPEC-1.2', self.SPEC, named(self.GOOD, seen)), ('v1', None))
        self.assertEqual(seen, self.PATHS)
        for files in ({self.PATHS[0]: REQ}, dict(self.GOOD, **{self.PATHS[1]: REQ})):
            version, finding = intent_files.version_of('SPEC-1.2', self.SPEC, named(files))
            self.assertIsNone(version)
            self.assertTrue(finding.startswith(BASE + 'specs/SPEC-1.2.md: a requirement it names '), finding)
            self.assertIn(self.PATHS[1], finding)
            self.assertFalse(finding.endswith(' is missing'), finding)

    def test_an_empty_list_and_another_kind_read_nothing(self):
        seen = []
        empty = SPEC.replace('[REQ-1]', '[]')
        self.assertEqual(intent_files.version_of('SPEC-1.2', empty, named({}, seen)), ('v1', None))
        self.assertEqual(intent_files.version_of('REQ-1', REQ, named({}, seen)), ('v2', None))
        self.assertEqual(seen, [])

    def test_a_text_that_is_no_id_gives_a_finding(self):
        for ident in ('x', 'docs/a.md', None):
            version, finding = intent_files.version_of(ident, '---\nid: x\n---\n', named({}))
            self.assertIsNone(version)
            self.assertIn(' is no id', finding)


class Forms(unittest.TestCase):
    def test_the_three_forms_and_their_places(self):
        self.assertEqual(intent_files.path_of('REQ-012'), BASE + 'requirements/REQ-012.md')
        self.assertEqual(intent_files.path_of('SPEC-012'), BASE + 'specs/SPEC-012.md')
        self.assertEqual(intent_files.path_of('SPEC-012.1'), BASE + 'specs/SPEC-012.1.md')
        self.assertEqual(intent_files.path_of('ADR-031'), BASE + 'decisions/ADR-031.md')

    def test_the_compilers_adr_pattern_is_the_readers(self):
        self.assertEqual(context_compiler._ADR_ID.pattern, intent_files._FORMS[2][0].pattern)
        self.assertEqual(intent_files._FORMS[2][1], 'adr')

    def test_what_is_no_id(self):
        for text in ('REQ-', 'req-1', 'REQ-1.md', 'SPEC-1.2.3', 'ARC-auth', 'docs/REQ-1', 'REQ-1#AC1', 'ADR-1\n', None):
            self.assertIsNone(intent_files.kind_of(text), text)
            self.assertIsNone(intent_files.path_of(text), text)


class Read(unittest.TestCase):
    def test_traced_and_adrs(self):
        traced, adrs, found = intent_files.read(contract(['REQ-1', 'SPEC-1.2', 'docs/x.md'], {'ADR-3': 'v4'}),
                                                reader(FILES))
        self.assertEqual(found, [])
        self.assertEqual(traced, {'REQ-1': REQ, 'SPEC-1.2': SPEC})
        self.assertEqual(adrs, {'ADR-3': ADR})

    def test_a_requirement_named_only_by_a_specification_is_read_and_is_no_item(self):
        seen = []
        traced, adrs, found = intent_files.read(contract(['SPEC-1.2']), reader(FILES, seen))
        self.assertEqual((list(traced), adrs, found), (['SPEC-1.2'], {}, []))
        self.assertIn(BASE + 'requirements/REQ-1.md', seen)
        bad = dict(FILES, **{BASE + 'requirements/REQ-1.md': 'no block'})
        traced, _, found = intent_files.read(contract(['SPEC-1.2']), reader(bad))
        self.assertEqual(traced, {})
        self.assertEqual(len(found), 1)

    def test_a_path_entry_is_not_read(self):
        seen = []
        self.assertEqual(intent_files.read(contract(['docs/x.md', 'a/b']), reader({}, seen)), ({}, {}, []))
        self.assertEqual(seen, [])

    def test_no_input_state_and_no_intent_versions_give_no_adr(self):
        for state in ({}, {'input_state': {}}, {'input_state': None}):
            self.assertEqual(intent_files.read(dict(state, traces_to=[]), reader({})), ({}, {}, []))

    def test_an_intent_versions_that_is_no_map(self):
        for versions in ([], 'v1', None):
            found = intent_files.read({'traces_to': [], 'input_state': {'intent_versions': versions}}, reader({}))[2]
            self.assertEqual(found, ['contract: input_state.intent_versions is not a map'])

    def test_an_input_state_that_is_no_map(self):
        found = intent_files.read({'traces_to': [], 'input_state': 'x'}, reader({}))[2]
        self.assertEqual(found, ['contract: input_state.intent_versions is not a map'])

    def test_an_adr_in_traces_to(self):
        self.assertEqual(intent_files.read(contract(['ADR-3']), reader(FILES))[2],
                         ['contract: traces_to holds the ADR id ADR-3'])

    def test_another_version_than_the_contract_names(self):
        for traces, versions in ((['REQ-1'], {'REQ-1': 'v1'}), ([], {'ADR-3': 'v1'})):
            traced, adrs, found = intent_files.read(contract(traces, versions), reader(FILES))
            self.assertEqual((traced, adrs, len(found)), ({}, {}, 1))

    def test_a_key_that_nothing_traces(self):
        self.assertEqual(intent_files.read(contract([], {'REQ-1': 'v2'}), reader(FILES))[2],
                         ['contract: intent_versions names REQ-1, which nothing traces'])
        self.assertEqual(intent_files.read(contract(['SPEC-1.2'], {'REQ-1': 'v2'}), reader(FILES))[2], [])

    def test_a_missing_file_is_the_readers_refusal(self):
        with self.assertRaises(Missing):
            intent_files.read(contract(['REQ-9']), reader(FILES))


class Parse(unittest.TestCase):
    def refused(self, text, ident, part):
        with self.assertRaises(intent_files._Refused) as caught:
            intent_files.parse(text, ident)
        self.assertIn(part, str(caught.exception))

    def test_the_forms_read(self):
        self.assertEqual(intent_files.parse(REQ, 'REQ-1')['evidence_profile'], {'security': ['human_security_review']})
        self.assertEqual(intent_files.parse(SPEC, 'SPEC-1.2')['traces_to'], ['REQ-1'])
        self.assertEqual(intent_files.parse(SPEC.replace('[REQ-1]', '[]'), 'SPEC-1.2')['traces_to'], [])

    def test_each_refusal(self):
        cases = (
            (REQ.replace('---\nid', 'id', 1), 'no front-matter block'),
            ('\n' + REQ, 'no front-matter block'),
            (REQ.replace('\n---\nText', '\nText'), 'no front-matter block'),
            (REQ.replace('title', 'status'), 'does not have'),
            (REQ.replace('title: A rule\n', 'title: A rule\ntitle: B\n'), 'a key twice'),
            (REQ.replace('id: REQ-1\n', ''), 'no id'),
            (REQ.replace('version: v2\n', ''), 'no version'),
            (REQ.replace('title: A rule\n', ''), 'no title'),
            (REQ.replace('id: REQ-1', 'id: REQ-2'), 'its id is not'),
            (REQ.replace('v2', '2'), 'its version is not'),
            (REQ.replace('title: A rule', 'title:   A rule'), 'line 4 is not'),
            (REQ.replace('title: A rule', 'title: A rule '), 'line 4 is not'),
            (REQ.replace('title: A rule', 'title:'), 'no value'),
            (REQ.replace('  security: [human_security_review]\n', ''), 'an empty evidence_profile'),
            (REQ.replace('[human_security_review]', '[]'), 'no evidence type'),
            (REQ.replace('[human_security_review]', 'human_security_review'), 'not a list'),
            (REQ.replace('[human_security_review]', '[a, a]'), 'an item twice'),
            (REQ.replace('[human_security_review]', '[a,b]'), 'an item out of form'),
            (REQ.replace('  security:', '    security:'), 'dimension'),
            (REQ.replace('review]\n', 'review]\n  security: [b]\n'), 'a dimension twice'),
            (REQ.replace('evidence_profile:', 'evidence_profile: x'), 'on the lines below'),
        )
        for text, part in cases:
            self.refused(text, 'REQ-1', part)

    def test_a_key_of_another_kind(self):
        for text, ident, line in (
                (REQ.replace('title: A rule\n', 'title: A rule\ntraces_to: [REQ-2]\n'), 'REQ-1', 'line 5'),
                (SPEC.replace('title: Detail\n', 'title: Detail\nevidence_profile:\n'), 'SPEC-1.2', 'line 5'),
                (ADR.replace('title: A choice\n', 'title: A choice\ntraces_to: [REQ-1]\n'), 'ADR-3', 'line 5'),
                (ADR.replace('title: A choice\n', 'title: A choice\nevidence_profile:\n'), 'ADR-3', 'line 5')):
            self.refused(text, ident, line + ': a key that a ')

    def test_a_specifications_traces_to(self):
        self.refused(SPEC.replace('traces_to: [REQ-1]\n', ''), 'SPEC-1.2', 'no traces_to')
        self.refused(SPEC.replace('[REQ-1]', '[SPEC-1]'), 'SPEC-1.2', 'no requirement id')
        self.refused(SPEC.replace('[REQ-1]', '[REQ-1, REQ-1]'), 'SPEC-1.2', 'an item twice')


class NamesAnIntentFile(unittest.TestCase):
    """TASK-358 AC2: a path into the intent folder, in each form the contract names."""

    def test_each_form_of_a_path_into_the_folder(self):
        state = writer.STATE_DIR
        for entry in (BASE + 'requirements/REQ-1.md', BASE + 'requirements/REQ-1.md#AC1', state + '/intent',
                      state + '/intent/', state + '/intent#x', state + '\\intent\\requirements\\REQ-1.md',
                      './' + BASE + 'x',
                      'docs/../' + BASE + 'x', state + '/./intent/x', state + '//intent/x', state.upper() + '/Intent/x',
                      '../' + BASE + 'x', '/' + BASE + 'x'):
            self.assertTrue(intent_files.names_an_intent_file(entry), entry)

    def test_what_is_no_path_into_the_folder(self):
        state = writer.STATE_DIR
        for entry in ('REQ-1', 'docs/a.md', state + '/handoffs/x', state + '/intention/x',
                      'docs/' + state + '/intent/x',
                      BASE + '../x', 'docs/a.md#' + BASE, '', None, 3):
            self.assertFalse(intent_files.names_an_intent_file(entry), entry)

    def test_read_refuses_such_an_entry_and_opens_nothing(self):
        for entry in (BASE + 'requirements/REQ-1.md', BASE + 'requirements/REQ-1.md#AC1', writer.STATE_DIR + '/intent'):
            seen = []
            traced, adrs, findings = intent_files.read(contract(['docs/a.md', entry]), reader(FILES, seen))
            self.assertEqual((traced, adrs, seen), ({}, {}, []))
            self.assertEqual(findings, ['contract: traces_to names a file of the intent folder by its path: ' + entry])


class ProfilesOf(unittest.TestCase):
    """TASK-358 AC1 and AC4."""

    REQ2 = ('---\nid: REQ-2\nversion: v1\ntitle: T\nevidence_profile:\n  security: [b, a]\n'
            '  architecture: [human_review]\n---\n')
    PLAIN = '---\nid: REQ-3\nversion: v1\ntitle: T\n---\n'
    SPEC = '---\nid: SPEC-1\nversion: v1\ntitle: S\ntraces_to: [REQ-2, REQ-3, REQ-1]\n---\n'
    ALL = dict(FILES, **{BASE + 'requirements/REQ-2.md': REQ2, BASE + 'requirements/REQ-3.md': PLAIN,
                         BASE + 'specs/SPEC-1.md': SPEC})

    def test_a_requirement_gives_its_profile_with_sorted_dimensions(self):
        self.assertEqual(intent_files.profiles_of('REQ-2', named(self.ALL)), ([('REQ-2', [
            {'dimension': 'architecture', 'evidence_types': ['human_review']},
            {'dimension': 'security', 'evidence_types': ['b', 'a']}])], None))
        self.assertEqual(intent_files.profiles_of('REQ-3', named(self.ALL)), ([], None))

    def test_a_specification_gives_the_profiles_of_the_requirements_it_names(self):
        seen = []
        found, finding = intent_files.profiles_of('SPEC-1', named(self.ALL, seen))
        self.assertIsNone(finding)
        self.assertEqual([x for x, _ in found], ['REQ-2', 'REQ-1'])
        self.assertEqual(seen, [BASE + 'specs/SPEC-1.md'] + [BASE + 'requirements/REQ-%d.md' % n for n in (2, 3, 1)])

    def test_each_refusal_is_one_finding(self):
        for ident, files, word in (
                ('REQ-1', {}, ' is missing'),
                ('REQ-1', {BASE + 'requirements/REQ-1.md': 'x\n'}, 'no front-matter block'),
                ('REQ-1', {BASE + 'requirements/REQ-1.md': None}, 'no text'),
                ('SPEC-1', {BASE + 'specs/SPEC-1.md': self.SPEC}, ' is missing'),
                ('SPEC-1', dict(self.ALL, **{BASE + 'requirements/REQ-3.md': 'x\n'}), 'no front-matter block'),
                ('ADR-3', self.ALL, 'no requirement or specification id'),
                ('docs/a.md', self.ALL, 'no requirement or specification id'),
                (None, self.ALL, 'no requirement or specification id')):
            found, finding = intent_files.profiles_of(ident, named(files))
            self.assertIsNone(found, (ident, word))
            self.assertIn(word, finding)

    def test_two_calls_share_no_container(self):
        first, _ = intent_files.profiles_of('REQ-2', named(self.ALL))
        second, _ = intent_files.profiles_of('REQ-2', named(self.ALL))
        first[0][1][1]['evidence_types'].append('z')
        self.assertEqual(second[0][1][1]['evidence_types'], ['b', 'a'])

    def test_version_of_gives_a_finding_for_a_text_that_is_no_str(self):
        for text in (None, b'x', 3):
            self.assertEqual(intent_files.version_of('REQ-1', text, named({})),
                             (None, BASE + 'requirements/REQ-1.md: no text'))
        version, finding = intent_files.version_of('SPEC-1', self.SPEC, named({BASE + 'requirements/REQ-2.md': None}))
        self.assertIsNone(version)
        self.assertIn('no text', finding)


class OtherWritingsAndAbsolutePaths(unittest.TestCase):
    """TASK-358 AC2, the mend of D-11701: an id written another way, and an absolute path into the intent folder."""

    OTHER = ('req-1', 'Req-1', 'spec-1.2', 'adr-1', ' REQ-1', 'REQ-1 ', 'REQ-1#AC1', 'REQ-1.md', 'REQ-1.MD', './REQ-1',
             '.\\REQ-1', './ REQ-1', '././req-1.md#AC1', 'REQ-1 .md')

    def test_each_other_writing_of_an_id(self):
        for entry in self.OTHER:
            self.assertTrue(intent_files.is_an_id_written_another_way(entry), entry)

    def test_an_id_and_an_ordinary_path_are_no_other_writing(self):
        for entry in ('REQ-1', 'SPEC-1', 'ADR-1', 'docs/REQ-1.md', 'docs/a.md', '../REQ-1', 'a/REQ-1', 'REQ-1/x',
                      'REQ', 'REQ-1x', 'x.md', '', None, 3):
            self.assertFalse(intent_files.is_an_id_written_another_way(entry), entry)

    def test_read_refuses_another_writing_and_opens_nothing(self):
        for entry in self.OTHER:
            seen = []
            traced, adrs, findings = intent_files.read(contract(['docs/a.md', entry]), reader(FILES, seen))
            self.assertEqual((traced, adrs, seen), ({}, {}, []), entry)
            self.assertEqual(findings, ['contract: traces_to holds an id written another way: ' + entry])

    def test_an_absolute_path_into_the_folder(self):
        state = writer.STATE_DIR
        for entry in ('E:/AIEOS/' + BASE + 'requirements/REQ-1.md', 'c:\\x\\' + state + '\\intent\\x',
                      'E:' + BASE + 'x', '/home/u/repo/' + BASE + 'x',
                      '\\\\host\\share\\' + BASE + 'x', ' ' + BASE + 'x'):
            self.assertTrue(intent_files.names_an_intent_file(entry), entry)
        for entry in ('E:/x/docs/a.md', '/x/' + state + '/handoffs/y', 'E:/x/' + state + '/intention/y'):
            self.assertFalse(intent_files.names_an_intent_file(entry), entry)


if __name__ == '__main__':
    unittest.main()
