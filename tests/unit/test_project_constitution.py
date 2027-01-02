"""Unit tests of aieos_bootstrap.project_constitution (task TASK-385): the one form of a project's own constitution,
what is absent and what is refused, the read at a commit through a stand-in of base_files.read_file, the lines told at a
start and the message for a project that has a constitution in neither place. No test runs Git or writes a file."""

import unittest
from unittest import mock

from aieos_bootstrap import base_files, project_constitution, scope_reconcile, writer

FILE = project_constitution.CONSTITUTION_FILE
HEAD = 'c' * 40
FIRST = ('  - id: INV-001\n    category: correctness\n    rule: "Every page is true: 1 # 2"\n    check: judgment\n'
         '    evidence_required: [human_review, ai_review]\n    severity: blocking\n'
         '    scope: { paths: ["docs/**", "*.md"] }\n    applicability: { task_types: [documentation, research] }\n')
SECOND = ('  - id: SEC-12\n    category: security\n    rule: "No password in a file"\n    check: deterministic\n'
          '    severity: warning\n')
GOOD = '# why\nversion: v3\n\nconstitution:\n' + FIRST + '    # between\n\n' + SECOND
NONE = 'version: v1\nconstitution: []\n'


def result(text):
    return project_constitution.parse(text)['result']


class TheForm(unittest.TestCase):
    def test_the_articles_of_a_text_in_the_form(self):
        """TASK-385 AC1: the articles in the Resume Check's form and in the order of the file, each one's lines as they
        are written, and exactly the keys of the answer; no article at all is a form of its own."""
        got = project_constitution.parse(GOOD)
        self.assertEqual((set(got), got['result'], got['findings']), (set(project_constitution.KEYS), 'present', []))
        self.assertEqual(got['articles'], [
            {'id': 'INV-001', 'scope': {'paths': ['docs/**', '*.md']},
             'applicability': {'task_types': ['documentation', 'research']}, 'violated': None},
            {'id': 'SEC-12', 'scope': None, 'applicability': None, 'violated': None}])
        self.assertEqual(got['blocks'], {'INV-001': FIRST[:-1], 'SEC-12': SECOND[:-1]})
        got = project_constitution.parse(NONE)
        self.assertEqual((got['result'], got['articles'], got['blocks']), ('present', [], {}))

    def test_the_evidence_that_the_articles_ask_for(self):
        """TASK-402 AC1: the types of each article that has an evidence_required, in their order, and no other
        article, also where a rule holds such words."""
        text = GOOD.replace('No password in a file', '    evidence_required: [lint]')
        got = project_constitution.parse(text)
        self.assertEqual(got['result'], 'present')
        self.assertEqual(project_constitution.evidence_of(got), {'INV-001': ['human_review', 'ai_review']})
        self.assertEqual(project_constitution.evidence_of(project_constitution.parse(NONE)), {})

    def test_a_rule_is_a_text_in_any_language(self):
        """TASK-385 AC1: a rule in letters of another script is taken and stands in its block as it is written."""
        rule = ''.join(chr(c) for c in (0x110, 0x1EB7, 0x63, 0x20, 0x4E2D, 0x20, 0x639))
        got = project_constitution.parse(GOOD.replace('No password in a file', rule))
        self.assertEqual(got['result'], 'present')
        self.assertIn('rule: "%s"' % rule, got['blocks']['SEC-12'])

    def test_what_is_out_of_the_form_is_refused(self):
        """TASK-385 AC1: each departure is refused with one finding that names the file, and gives no article."""
        bad = {
            'an empty file': '', 'a comment alone': '# x\n', 'no version': GOOD.replace('version: v3\n', ''),
            'version zero': GOOD.replace('v3', 'v0'), 'a zero before the version': GOOD.replace('v3', 'v03'),
            'version words': GOOD.replace('v3', 'latest'), 'the version later': 'constitution: []\nversion: v1\n',
            'the version alone': 'version: v1\n', 'the key without an article': 'version: v1\nconstitution:\n',
            'more after no article': NONE + 'x: 1\n', 'an article after no article': NONE + FIRST,
            'another key after': GOOD + 'x: 1\n', 'a key between': GOOD.replace('constitution:', 'x: 1\nconstitution:'),
            'a small id': GOOD.replace('INV-001', 'inv-001'), 'an id without a number': GOOD.replace('INV-001', 'INV'),
            'an id twice': GOOD.replace('SEC-12', 'INV-001'), 'no id': GOOD.replace('  - id: SEC-12\n', ''),
            'a category of no kind': GOOD.replace('category: security', 'category: governance'),
            'a severity of no kind': GOOD.replace('severity: warning', 'severity: high'),
            'a severity in capitals': GOOD.replace('severity: warning', 'Severity: warning'),
            'no severity': GOOD.replace('    severity: warning\n', ''),
            'a check of no kind': GOOD.replace('check: deterministic', 'check: tool'),
            'no evidence for a judgment': GOOD.replace('    evidence_required: [human_review, ai_review]\n', ''),
            'no evidence in the list': GOOD.replace('[human_review, ai_review]', '[]'),
            'evidence for a deterministic check': GOOD.replace('check: deterministic\n', 'check: deterministic\n'
                                                               '    evidence_required: [human_review]\n'),
            'two fields in another order': GOOD.replace('    check: deterministic\n    severity: warning\n',
                                                        '    severity: warning\n    check: deterministic\n'),
            'a rule without quotes': GOOD.replace('"No password in a file"', 'No password'),
            'a rule of blanks': GOOD.replace('No password in a file', '  '),
            'a rule with a quote': GOOD.replace('No password', 'No "password"'),
            'a rule with a backslash': GOOD.replace('No password', 'No \\x41'),
            'a scope without quotes': GOOD.replace('["docs/**", "*.md"]', '[docs/**]'),
            'a scope without a path': GOOD.replace('["docs/**", "*.md"]', '[]'),
            'components': GOOD.replace('{ paths: ["docs/**", "*.md"] }', '{ components: [core] }'),
            'a path from the root sign': GOOD.replace('"*.md"', '"/a.md"'),
            'a path upwards': GOOD.replace('"*.md"', '"docs/../a.md"'),
            'a path with a blank': GOOD.replace('*.md', 'a b'),
            'no task type': GOOD.replace('[documentation, research]', '[]'),
            'a key that nothing reads': GOOD + '    tool: x\n',
            'a comment after a value': GOOD.replace('warning', 'warning # x'),
            'a tab': GOOD.replace('    severity: warning', '\tseverity: warning'),
            'line ends': GOOD.replace('\n', '\r\n'),
            'a mark': chr(0xFEFF) + GOOD, 'a line separator': GOOD.replace('No password', 'No' + chr(0x2028)),
            'other indents': GOOD.replace('  - id: SEC-12', '- id: SEC-12')}
        self.assertEqual(result(GOOD), 'present')
        for name, text in bad.items():
            self.assertNotEqual(text, GOOD, name)
            got = project_constitution.parse(text)
            self.assertEqual((got['result'], got['articles'], got['blocks']), ('refused', None, None), name)
            self.assertEqual(len(got['findings']), 1, name)
            self.assertTrue(got['findings'][0].startswith(FILE + ': '), (name, got))
            self.assertNotIn('raised', got['findings'][0], name)
        for text in (None, 3, b'version: v1\n', ['x']):
            self.assertEqual(result(text), 'refused')

    def test_a_departure_inside_an_article_names_it_and_its_field(self):
        """TASK-385 AC1: inside an article the finding holds the article's id and the name of the field, for a field it
        must have and for one it may have, out of form, out of its place, there twice or not known. For a field it may
        have or one not known that holds for a line that begins with a blank and whose first letters are not "- "; any
        other line there stands outside the article, and the finding quotes it without an id (no case here)."""
        scope, tasks = FIRST.splitlines()[6:]
        for name, field, old, new in (
                ('INV-001', 'category', 'category: correctness', 'category: governance'),
                ('INV-001', 'rule', 'rule: "Every', 'rule: Every'),
                ('INV-001', 'check', 'check: judgment', 'check: tool'),
                ('INV-001', 'evidence_required', '[human_review, ai_review]', '[]'),
                ('INV-001', 'severity', 'severity: blocking', 'severity: high'),
                ('INV-001', 'scope', '["docs/**", "*.md"]', '[docs/**]'),
                ('INV-001', 'scope', '["docs/**", "*.md"]', '[]'),
                ('INV-001', 'scope', scope, '    scope: { components: [core] }'),
                ('INV-001', 'scope', scope, scope + '\n' + scope), ('INV-001', 'scope', scope, scope[1:]),
                ('INV-001', 'scope', scope + '\n' + tasks, tasks + '\n' + scope),
                ('INV-001', 'applicability', '[documentation, research]', '[]'),
                ('SEC-12', 'evidence_required', 'deterministic\n', 'deterministic\n    evidence_required: [x]\n'),
                ('SEC-12', 'evidence_required', 'deterministic\n', 'deterministic\n    evidence_required: []\n'),
                ('SEC-12', 'tool', 'warning\n', 'warning\n    tool: x\n'),
                ('SEC-12', 'enforcement', 'warning\n', 'warning\n    enforcement: x\n')):
            self.assertEqual(GOOD.count(old), 1, old)
            got = project_constitution.parse(GOOD.replace(old, new))
            self.assertEqual((got['result'], len(got['findings'])), ('refused', 1), new)
            self.assertTrue(got['findings'][0].startswith('%s: article %s: ' % (FILE, name)), got)
            self.assertIn(field, got['findings'][0])

    def test_every_word_of_the_form_is_taken(self):
        """TASK-385 AC1: each category, each check and each severity that the form names."""
        for old, words in (('category: security', ('architecture', 'correctness', 'security', 'operational')),
                           ('severity: warning', ('blocking', 'warning', 'advisory'))):
            for word in words:
                self.assertEqual(result(GOOD.replace(old, old.split(' ')[0] + ' ' + word)), 'present', word)
        self.assertEqual(result(GOOD.replace('check: judgment', 'check: partial')), 'present')


class TheRead(unittest.TestCase):
    def read(self, *answers):
        with mock.patch.object(base_files, 'read_file', mock.Mock(side_effect=answers)) as reader:
            got = project_constitution.read('repo', HEAD, 'run')
        self.assertEqual(reader.call_args_list[0], mock.call('repo', HEAD, FILE, 'run'))
        return got

    def test_present_and_absent(self):
        """TASK-385 AC1: the articles with the file's blob id; absent only for a missing directory or a missing file."""
        got = self.read(({'blob': 'b' * 40, 'text': GOOD}, None))
        self.assertEqual((got['result'], got['blob'], len(got['articles'])), ('present', 'b' * 40, 2))
        for found in ([writer.STATE_DIR + ' is missing'], [FILE + ' is missing']):
            self.assertEqual(self.read((None, found))['result'], 'absent', found)

    def test_refused_is_never_absent(self):
        """TASK-385 AC1: any other finding of the reader, and a file out of the form, give "refused"."""
        for why in ('cat-file -p exited with 128', FILE + ' is a symbolic link', FILE + ' is a submodule',
                    FILE + ' is a tree, not a blob', FILE + ' does not decode as UTF-8', 'argument: repo is not a str'):
            got = self.read((None, [why]))
            self.assertEqual((got['result'], got['findings']),
                             ('refused', ['constitution: %s was not read: %s' % (FILE, why)]))
        self.assertEqual(self.read(({'blob': 'b' * 40, 'text': ''}, None))['result'], 'refused')

    def test_a_folder_named_alone(self):
        """TASK-385 AC1: a scope that is the path of a folder is refused, with the form to write; where that look
        failed nothing is refused, a limit shown and not closed."""
        text = GOOD.replace('"docs/**", "*.md"', '"docs"')
        for why, want in (('docs is a tree, not a blob', 'refused'), ('cat-file -p exited with 128', 'present')):
            got = self.read(({'blob': 'b' * 40, 'text': text}, None), (None, [why]))
            self.assertEqual(got['result'], want, why)
            self.assertTrue(want == 'present' or got['findings'][0].startswith(
                '%s: article INV-001: its scope names the folder "docs" alone' % FILE), got)
            self.assertTrue(want == 'present' or 'write "docs/**"' in got['findings'][0], got)


class WhatIsTold(unittest.TestCase):
    def told(self, text, listed=b'docs/a.md\0README.md\0'):
        """The lines for a repository that holds the text and the listed files."""
        def run(repo, args, timeout=30):
            return {'exit': 0, 'out': listed, 'err': b'', 'error': None}
        answer = (None, [FILE + ' is missing']) if text is None else ({'blob': 'b' * 40, 'text': text}, None)
        with mock.patch.object(base_files, 'read_file', mock.Mock(return_value=answer)):
            return project_constitution.told('repo', HEAD, run)

    def test_an_article_without_a_scope_and_a_scope_that_meets_nothing(self):
        """TASK-385 AC1: one line for each article without a scope and one for each path that meets no file; none for a
        constitution without an article, one that is absent and one that is refused."""
        lines = self.told(GOOD)
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith('constitution: article SEC-12 of %s has no scope' % FILE), lines)
        lines = self.told(GOOD.replace('*.md', 'dcos/**'))
        self.assertEqual(len(lines), 2, lines)
        self.assertTrue(lines[1].startswith(
            'constitution: article INV-001 of %s names "dcos/**", which meets no file' % FILE), lines)
        for text in (NONE, None, GOOD.replace('v3', 'v0')):
            self.assertEqual(self.told(text), [])

    def test_neither_place(self):
        """TASK-385 AC2: the message is given only when the fixed file or a folder above it is missing, and the two
        lines that it tells to write are in the form."""
        fixed = scope_reconcile.CONSTITUTION_PATH
        for found in (['docs is missing'], ['docs/pre-genesis is missing'], [fixed + ' is missing']):
            words = project_constitution.neither(found)
            self.assertTrue(words.startswith(FILE + ' is missing; '), found)
            for line in NONE.splitlines():
                self.assertIn('"%s"' % line, words)
        for found in (None, [], ['cat-file -p exited with 128'], [fixed + ' is a symbolic link'], ['src is missing']):
            self.assertIsNone(project_constitution.neither(found), found)
        self.assertEqual(result(NONE), 'present')


if __name__ == '__main__':
    unittest.main()
