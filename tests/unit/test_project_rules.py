"""Unit tests of aieos_bootstrap.project_rules (task TASK-383): the one form of a project's own rules, what is absent
and what is refused, and the read at a commit through a stand-in of base_files.read_file. No test runs Git or writes a
file; the only file read is this repository's policy file, with pathlib's read_bytes."""

import hashlib
import pathlib
import string
import unittest
from unittest import mock

from aieos_bootstrap import base_files, capture_submit, claude_code, governor, project_parts, project_rules
from aieos_bootstrap import resume_check, scope_drift, scope_reconcile

ROOT = pathlib.Path(__file__).resolve().parents[2]
RULE = '  - match: { paths: ["%s"] }\n    risk: %s\n'
GOOD = ('# rules\nparts: []\npolicy_version: v3\n\nrisk_rules:\n' + RULE % ('*.md", "docs/notes/**', 'low')
        + '  # why\n\n' + RULE % ('app/**', 'critical'))
ADAPTERS = 'adapters:\n  - adapter: x\n    tier: T0\n'


def result(text):
    return project_rules.rules_text(text)['result']


def alone(text):
    """The result that the look for the two keys of the rules gives by itself, with the look at the keys of the whole
    file (project_parts; task TASK-398) taken out and the line on parts taken as said, so that a fault of the one is not
    hidden by the other."""
    for given in ('absent', 'present'):  # a file that names no rules is absent; any other has its line on parts
        plain = {'result': given, 'parts': [], 'findings': []}
        with mock.patch.object(project_parts, 'parts_of', lambda text, plain=plain: plain):
            got = result(text)
        if got == 'absent':
            break
    return got


def both(text):
    """The result of the file, and the one without the look at its keys, as one set."""
    return {result(text), alone(text)}


class TheForm(unittest.TestCase):
    def test_the_rules_go_through_the_parser_of_the_present_rules(self):
        """TASK-383 AC1: a text in the form gives rules and a version that scope_reconcile reads as written, wherever
        the other keys of the file stand; the answer has exactly KEYS."""
        for text in (GOOD, GOOD + ADAPTERS, ADAPTERS + GOOD, GOOD + 'granted_work: [drafting]\n# "a", match: x\n'):
            got = project_rules.rules_text(text)
            self.assertEqual((set(got), got['result'], got['findings']), (set(project_rules.KEYS), 'present', []), text)
            self.assertEqual(scope_reconcile.rules_from_policy(got['text']),
                             [{'match': ['*.md', 'docs/notes/**'], 'class': 'low'},
                              {'match': ['app/**'], 'class': 'critical'},
                              {'match': list(scope_reconcile.FLOOR_PATHS), 'class': 'critical'}])
            self.assertEqual(scope_reconcile.policy_block(got['text'])[0], 'policy_version: v3')
        self.assertEqual(result(GOOD.replace('app/', 'risk_rules/')), 'present')  # a path may hold a key's name
        for version in ('v1', 'v9', 'v10', 'v208'):
            text = project_rules.rules_text(GOOD.replace('v3', version))['text']
            self.assertEqual(scope_reconcile.policy_block(text)[0], 'policy_version: ' + version)
        for risk in ('medium', 'high', 'critical'):
            text = project_rules.rules_text(GOOD.replace('critical', risk))['text']
            self.assertEqual(scope_reconcile.rules_from_policy(text)[1], {'match': ['app/**'], 'class': risk})
        for note in ('  # why', '#  - match: { paths: ["b/**"] }', '# risk_rules: none yet'):  # comments between rules
            self.assertEqual(project_rules.rules_text(GOOD.replace('  # why', note))['text'],
                             project_rules.rules_text(GOOD)['text'], note)

    def test_a_file_that_names_no_rules_is_absent(self):
        """TASK-383 AC3: no key of the rules, a comment that names one, escapes that hide none and this repository's own
        policy file. As TASK-398 AC1 changes it: a key that AIEOS does not know is refused by project_parts, and the
        look for the rules alone still finds none."""
        real = (ROOT / project_rules.POLICY_FILE).read_bytes().decode('utf-8')
        for text in ('', ADAPTERS, '# risk_rules:\n', '   # policy_version: v1\n', "# the app's risk rules\n", real,
                     ADAPTERS + 'base_branch: "caf\\u00e9 \\x41 \\U0001F600 \\U0010FFFF"\n'):
            self.assertEqual(both(text), {'absent'}, text)
        text = ADAPTERS + 'note: "caf\\u00e9 \\x41 \\U0001F600 \\U0010FFFF"\n'
        self.assertEqual((result(text), alone(text)), ('refused', 'absent'))

    def test_what_names_the_rules_and_is_out_of_form_is_refused(self):
        """TASK-383 AC2: each departure from the form is refused with a finding that names the file, never absent."""
        rule = RULE % ('a.md', 'low')
        version = 'policy_version: v1\n'
        bad = {
            'no version': 'risk_rules:\n' + rule, 'no rules': version, 'an empty list': version + 'risk_rules:\n',
            'a value': version + 'risk_rules: []\n', 'a quoted key': version + '"risk_rules":\n' + rule,
            'another case': version + 'Risk_Rules:\n' + rule, 'a blank after': version + 'risk_rules: \n' + rule,
            'rules twice': version + 'risk_rules:\n' + rule + 'risk_rules:\n' + rule,
            'version twice': version + version + 'risk_rules:\n' + rule,
            'version zero': 'policy_version: v0\nrisk_rules:\n' + rule,
            'a zero before the version': 'policy_version: v01\nrisk_rules:\n' + rule,
            'version words': 'policy_version: latest\nrisk_rules:\n' + rule,
            'a digit of another script': 'policy_version: v1' + chr(0x661) + '\nrisk_rules:\n' + rule,
            'a first digit of another script': 'policy_version: v' + chr(0x661) + '\nrisk_rules:\n' + rule,
            'a line of another blank': version + 'risk_rules:\n' + rule + chr(0xA0) + '\n' + rule,
            'a class of no kind': version + 'risk_rules:\n' + RULE % ('a.txt', 'none'),
            'no risk': version + 'risk_rules:\n' + rule + '  - match: { paths: ["b"] }\n',
            'two matches': version + 'risk_rules:\n  - match: { paths: ["b"] }\n' + rule,
            'a rule in two halves': version + 'risk_rules:\n  - match: { paths: ["b"] }\n' + rule + '    risk: low\n',
            'no path': version + 'risk_rules:\n  - match: { paths: [] }\n    risk: low\n',
            'an unquoted path': version + 'risk_rules:\n  - match: { paths: [a.txt] }\n    risk: low\n',
            'tags': version + 'risk_rules:\n  - match: { component_tags: [auth] }\n    risk: high\n',
            'quoted tags': version + 'risk_rules:\n  - match: { component_tags: ["auth"] }\n    risk: high\n',
            'a quoted key alone': '"risk_rules":\n' + rule, 'another case alone': 'Policy-Version: v1\n',
            'touches': version + 'risk_rules:\n  - match: { touches: [intent] }\n    risk: high\n',
            'a comment after': version + 'risk_rules:\n' + rule.replace('low', 'low # why'),
            'other indents': version + 'risk_rules:\n' + rule.replace('  - ', '- '),
            'a tab': version + 'risk_rules:\n' + rule.replace('    risk', '\trisk'),
            'line ends': (version + 'risk_rules:\n' + rule).replace('\n', '\r\n'),
            'a mark': chr(0xFEFF) + version + 'risk_rules:\n' + rule,
            'both keys indented': ' ' + version + ' risk_rules:\n' + rule, 'a key indented alone': '  risk_rules:\n',
            'a key below another': 'policy:\n  policy_version: v1\n', 'a key in a list': '- risk_rules: []\n',
            'a key without its colon': '  ? "risk_rules"\n  : []\n',
            'a key inside braces': '{ adapters: [], "risk_rules": [] }\n',
            'its colon on the next line': '{ adapters: [], risk_rules\n  : [] }\n',
            'an escape in a key': '"\\x72isk_rules": []\n', 'a long escape': '"policy_\\U00000076ersion": v1\n',
            'a key with a quote in it': "risk'rules: []\n", 'a key with a digit in it': 'policy 2 version: v1\n',
            'a short escape': '"risk_\\u0072ules": []\n', 'a split key': '? "risk_\\\n  rules"\n: []\n',
            'a tag before a key': '? !!str\n  risk_rules\n: []\n',
            'an anchor before a key': '? &a\n  "policy_version"\n: v1\n',
            'a key by its alias': 'a: &k risk_rules\n*k : []\n',
            'rules and an escape': version + 'risk_rules:\n' + rule + 'x: { "risk\\x5frules": [] }\n',
            'rules and a split key': version + 'risk_rules:\n' + rule + '? "policy_\\\n  version"\n: v2\n',
            'rules named in a value': version + 'risk_rules:\n' + rule + 'note: see risk_rules\n',
            'a backslash in a path': version + 'risk_rules:\n' + RULE % ('a\\b', 'low'),
            'rules and an indented key': version + 'risk_rules:\n' + rule + 'more:\n  risk_rules:\n',
            'a key behind a quoted text': '{ note: "a\n  # b", risk_rules: [] }\n',
            'one behind single quotes': "{ note: 'a\n# b' , policy_version: v1 }\n",
            'one behind two blanks': '{ note: "a\n# b"  , risk_rules: [] }\n',
            'an escape behind a quoted text': '{ note: "a\n  # b", "\\x72isk_rules": [] }\n',
            'rules and an escape behind one': version + 'risk_rules:\n' + rule + 'x: ["a\n# b", "\\x72isk_rules"]\n',
            'an escaped line feed in a key': '"risk_\\x0arules": []\n',
            'a key behind another blank': '{ note: a\n' + chr(0xA0) + '# b, risk_rules: [] }\n',
            'rules and one behind a text': version + 'risk_rules:\n' + rule + 'x: { y: "a\n# b", risk_rules: [] }\n',
            'one behind a text before them': '"a\n# b": risk_rules\n' + version + 'risk_rules:\n' + rule,
            'one behind a text in the rules': version + 'risk_rules:\n' + rule + '# b", risk_rules: []\n' + rule,
            'a rule that lost its indent': version + 'risk_rules:\n' + rule + (RULE % ('app/**', 'high'))[2:],
            'a rule behind another blank': version + 'risk_rules:\n' + rule + chr(0xA0) + RULE % ('app/**', 'high'),
            'a line of braces after': version + 'risk_rules:\n' + rule + '{ x: 1 }\n',
            'a rule under another key': version + 'risk_rules:\n' + rule + 'more:\n' + RULE % ('app/**', 'high'),
            'one with its key in quotes': version + 'risk_rules:\n' + rule + 'more: [{ "Match" : x }]\n',
            'a rule before the rules': version + 'more:\n' + RULE % ('app/**', 'high') + 'risk_rules:\n' + rule,
            'a version that goes on': version + '  2\nrisk_rules:\n' + rule,
            'one that goes on after a gap': 'risk_rules:\n' + rule + version + '\n# why\n   2\n',
            'a tab behind a quoted text': '{ note: "a\n# b"\t, risk_rules: [] }\n',
            'a mark before another key': chr(0xFEFF) + ADAPTERS + version + 'risk_rules:\n' + rule,
            'a key behind a quoted key': '{ "a\n# b": 1, risk_rules: [] }\n',
            'a key behind a list': '{ x: ["a\n# b"], risk_rules: [] }\n',
            'a key behind braces': '{ x: { y: "a\n# b" }, risk_rules: [] }\n',
            'a line separator': version + 'risk_rules:\n' + RULE % ('a' + chr(0x2028), 'low'),
        }
        line = 'parts: []\n'
        self.assertEqual(result(line + version + 'risk_rules:\n' + rule), 'present')
        for name, text in bad.items():
            got = project_rules.rules_text(text)
            self.assertEqual((got['result'], got['blob'], got['text']), ('refused', None, None), name)
            self.assertEqual(len(got['findings']), 1, name)
            self.assertTrue(got['findings'][0].startswith(project_rules.POLICY_FILE + ': '), name)
            self.assertNotIn('raised', got['findings'][0], name)
            self.assertNotIn('which parts the project has', got['findings'][0], name)
            self.assertEqual(alone(text), 'refused', name)
        text = version + 'risk_rules:\n  - match: { paths: ["*", "*"] }\n    risk: high\n'
        for k in range(len(text)):  # one character too many or too few, wherever it stands
            for more in (' ' + text[k:], ',' + text[k:], text[k + 1:]):
                if text[:k] + more != text[:-1]:  # without the last line feed it is in the form
                    self.assertEqual(both(text[:k] + more), {'refused'}, text[:k] + more)
        for key in ('risk_rules', 'policy_version'):  # one character as an escape, in a key alone and in a second one
            for k in range(len(key)):
                for form in ('\\x%02x', '\\x%02X', '\\u%04x', '\\u%04X', '\\U%08x', '\\U%08X'):
                    for letter in (key[k], key[k].upper()):
                        hidden = '{ "%s": [] }\n' % (key[:k] + form % ord(letter) + key[k + 1:])
                        for text in (hidden, GOOD + 'x: ' + hidden):
                            self.assertEqual(both(text), {'refused'}, text)
        for digit in '0123456789abcdefABCDEF':  # with rules no escape is taken
            for kind in 'xuU':
                self.assertEqual(both(GOOD + 'base_branch: "\\' + kind + digit + '"\n'), {'refused'}, kind + digit)
        for code in (*range(10), *range(11, 32), *range(0x7F, 0xA0), 0xFEFF, 0x2028, 0x2029):
            self.assertEqual(both(GOOD + 'base_branch: ' + chr(code) + '\n'), {'refused'}, hex(code))
        for code in (*range(33, 127), 0xE9, 0x661):  # the first character after the rules; a # begins a comment
            want = 'present' if chr(code) in string.ascii_letters + '_#' else 'refused'
            self.assertEqual(alone(GOOD + chr(code) + 'x: 1\n'), want, chr(code))
            self.assertEqual(result(GOOD + chr(code) + 'x: 1\n'), 'present' if code == 35 else 'refused', chr(code))
        for key in project_parts.KNOWN:  # as TASK-398 AC1 changes it: a known key may stand behind the rules
            if key not in ('policy_version', 'risk_rules', 'parts'):
                self.assertEqual(result(GOOD + key + ': 1\n'), 'present', key)
        for word in ('match', 'Match ', '"match"', "'match'", "'MATCH'  "):
            self.assertEqual(both(GOOD + 'adapters: [{ ' + word + ': x }]\n'), {'refused'}, word)

    def test_a_pattern_has_the_one_form(self):
        """TASK-383 AC2: a rule with a pattern out of the form of point 6 of the rules' section 2 is refused, also
        when a pattern in the form stands before it; patterns in the form are taken."""
        good = ('*.md', 'Makefile', 'app/**', '**/x/**', '**', '.github/**', 'a-b_c.d/*.py', '..a/b..', '*',
                string.ascii_letters + string.digits + '._-*')
        bad = ('/app/**', './app/**', 'app/', 'app//b', '../b', 'app/..', 'a/./b', 'app/**.py', '***', 'app/?.py',
               'app/{a}/**', '!app/**', 'C:/app/**', 'my app/**', 'app/** ', 'a,b', 'a]b', 'a"b', 'a\\b', '', chr(0xE9))
        bad += ('app/.',) + tuple('a%sb' % c for c in ' ' + string.punctuation if c not in '._-*/')
        for patterns, want in ((good, 'present'), (bad, 'refused')):
            for path in patterns:
                for paths in (path, 'x.txt", "' + path):
                    text = 'parts: []\npolicy_version: v1\nrisk_rules:\n' + RULE % ('**', 'medium')
                    text += RULE % (paths, 'critical')
                    self.assertEqual(result(text), want, paths)

    def test_a_low_rule_that_is_not_for_texts_is_refused(self):
        """TASK-384 AC1: the finding names the file, the number of the rule, the path and the least class; the text with
        medium in its place is taken."""
        for path in ('**', '*', 'app/**', 'Docs/**', 'docs*/**', 'docs', 'a.py'):
            text = GOOD + RULE % (path, 'low')
            got = project_rules.rules_text(text)
            self.assertEqual((got['result'], len(got['findings'])), ('refused', 1), path)
            self.assertTrue(got['findings'][0].startswith(
                '%s: rule 3 gives low to "%s"; ' % (project_rules.POLICY_FILE, path)), got)
            self.assertIn('medium is the least', got['findings'][0])
            self.assertEqual(result(GOOD + RULE % (path, 'medium')), 'present', path)

    def test_every_line_break_shows_a_key(self):
        """TASK-383 AC2: after any line break that str.splitlines knows, also behind a comment or before a #, a key
        counts as named, so a file whose lines do not end in a line feed is refused and never absent."""
        for code in (0x0B, 0x0C, 0x0D, 0x1C, 0x1D, 0x1E, 0x85, 0x2028, 0x2029):
            for text in ('adapters:\nrisk_rules:\npolicy_version: v1\n', '# why\npolicy_version: v1\n',
                         '{ note: a\n# b, risk_rules: [] }\n'):
                self.assertEqual(both(text.replace('\n', chr(code))), {'refused'}, (hex(code), text))

    def test_a_text_of_two_bytes_a_letter_shows_a_key(self):
        """TASK-383 AC2: a file written in UTF-16, in either byte order, whose bytes also decode as UTF-8, is refused
        when it names a key, by an escape too. As TASK-398 AC1 changes it: one that names none is refused too,
        since its lines begin with no known key, and the look for the rules alone still finds none."""
        for form in ('utf-16-le', 'utf-16-be'):
            for text, want in (('risk_rules: []\n', 'refused'), ('"\\x72isk_rules": []\n', 'refused'),
                               ('# why\n"policy_\\u0076ersion": v1\n', 'refused'), (ADAPTERS, 'absent')):
                text = text.encode(form).decode('utf-8')
                self.assertEqual((result(text), alone(text)), ('refused', want), (form, text))

    def test_a_text_that_is_none_is_refused(self):
        """TASK-383 AC2: an argument that is not a text gives "refused" and raises nothing."""
        for text in (None, 3, b'risk_rules:\n', ['x']):
            self.assertEqual(result(text), 'refused')


class TheRead(unittest.TestCase):
    def read(self, answer, run='run'):
        with mock.patch.object(base_files, 'read_file', mock.Mock(return_value=answer)) as reader:
            got = project_rules.read('repo', 'c' * 40, run)
        reader.assert_called_once_with('repo', 'c' * 40, project_rules.POLICY_FILE, run)
        return got

    def test_the_three_outcomes(self):
        """TASK-383 AC1 to AC3: the file's rules with its blob id; absent for a missing directory, a missing file and a
        file without rules; refused for a file out of form."""
        got = self.read(({'blob': 'b' * 40, 'text': GOOD}, None))
        self.assertEqual((got['result'], got['blob']), ('present', 'b' * 40))
        self.assertEqual(got['text'], project_rules.rules_text(GOOD)['text'])
        for found in (['.' + 'aieos is missing'], [project_rules.POLICY_FILE + ' is missing']):
            self.assertEqual(self.read((None, found))['result'], 'absent', found)
        for text, want in ((ADAPTERS, 'absent'), ('risk_rules: []\n', 'refused')):
            got = self.read(({'blob': 'b' * 40, 'text': text}, None))
            self.assertEqual((got['result'], got['blob']), (want, None))

    def test_a_read_that_failed_is_not_an_absent_file(self):
        """TASK-383 AC2 as TASK-384 AC5 adds to it: any finding of the reader but the two of a missing file gives
        "refused" with that finding, which names the policy file, or the commit when Git does not answer that it is
        one."""
        answer = {'exit': 0, 'out': b'commit\n', 'err': b'', 'error': None}
        runs = [(lambda *a: answer, project_rules.POLICY_FILE)]
        for bad in (dict(answer, exit=128), dict(answer, error='timeout'), dict(answer, out=b'tree\n'), None):
            runs.append((lambda *a, bad=bad: bad, 'the commit ' + 'c' * 40))
        for why in ('cat-file -p exited with 128', project_rules.POLICY_FILE + ' is a symbolic link',
                    'argument: repo is not a str', project_rules.POLICY_FILE + ' does not decode as UTF-8'):
            for run, what in runs:
                got = self.read((None, [why]), run)
                self.assertEqual((got['result'], got['findings']),
                                 ('refused', ['policy: %s was not read: %s' % (what, why)]))

    def test_the_path_of_a_submodule_is_neither_refused_nor_told(self):
        """TASK-384 AC3 and AC4, a limit shown and not closed: base_files calls the path a submodule and no tree, and
        the list of files holds that path, so a rule that names it stands without a word."""
        text = 'parts: []\npolicy_version: v1\nrisk_rules:\n' + RULE % ('vendor/lib', 'high')
        for why, want in (('vendor/lib is a submodule', 'present'), ('vendor/lib is a tree, not a blob', 'refused')):
            answers = [({'blob': 'b' * 40, 'text': text}, None), (None, [why])]
            with mock.patch.object(base_files, 'read_file', mock.Mock(side_effect=answers)):
                got = project_rules.read('repo', 'c' * 40, 'run')
            self.assertEqual(got['result'], want, why)
        listed = {'exit': 0, 'out': b'a.md\0vendor/lib\0', 'err': b'', 'error': None}
        given = project_rules.rules_text(text)['text']
        self.assertEqual(project_rules.unmet('repo', 'c' * 40, given, lambda *a: listed), [])

    def test_what_is_told_is_read_as_before(self):
        """TASK-388 AC4: "docs/**" covers no file that is itself named docs for the start check; the lines told of a
        pattern that meets no file do not follow that: neither that file nor a submodule makes one."""
        listed = {'exit': 0, 'out': b'docs\0vendor/lib\0', 'err': b'', 'error': None}
        pairs = [('rule 1', 'docs/**'), ('rule 2', 'vendor/lib/**'), ('rule 3', 'app/**')]
        words = ('policy', 'rules', 'f')
        told = project_rules.unmet_patterns('repo', 'c' * 40, lambda: pairs, words, lambda *a: listed)
        self.assertEqual(len(told), 1, told)
        self.assertIn('"app/**"', told[0])
        rule = {'match': {'paths': ['docs/**']}, 'risk': 'low'}
        self.assertEqual(len(project_rules.covering([rule], ['docs'])[1]), 1)

    def test_a_write_path_that_is_not_one_file(self):
        """TASK-385 AC3: one finding for each entry with a "*", a backslash, an empty name or a name that ends with "."
        or a space, which names the entry; none for the path of one file, whatever its letters. The last four are
        limits: a ":", a short name of Windows, a control character and the path of a folder are not seen."""
        bad = ('d*/x.py', '*.md', 'docs/**', 'docs/../app/x.py', '../x.py', './x.py', 'docs/.', 'docs/', '/x.py', '',
               'a//b', 'docs\\x.py', 'app/x.py.', 'app /x.py', 'x.py ')
        good = ('x.py', 'docs/a.md', '.github/x.yml', '.env', '..a/b', 'a b/c d.txt', chr(0x111) + '/x.md',
                'docs/a.md:b', 'docs/A~1.MD', 'docs/a\tb.md', 'docs')
        for path in bad:
            found = project_rules.not_one_file(['ok.md', path])
            self.assertEqual(len(found), 1, path)
            self.assertIn('the write path %r is not the path of one file' % path, found[0])
        self.assertEqual(project_rules.not_one_file(good), [])
        self.assertEqual(len(project_rules.not_one_file(bad)), len(bad))

    def test_what_stands_at_a_write_path(self):
        """TASK-388 AC3: a file, one that is no text or too long, and a missing path are places to write; a folder, a
        link, a submodule, a path below one of them or below a file, a name that is not looked up and a failed look
        each give one finding that names the path."""
        for found in (None, ['a/b.md is missing'], ['a is missing'], ['a/b.md does not decode as UTF-8'],
                      ['the blob a/b.md is over MAX_BYTES (1048576)']):
            with mock.patch.object(base_files, 'read_file', mock.Mock(return_value=(None, found))):
                self.assertEqual(project_rules.not_a_file('r', 'c' * 40, ['a/b.md'], 'run'), [], found)
        for found in ('a/b.md is a tree, not a blob', 'a/b.md is a symbolic link', 'a is a submodule',
                      'a is a blob, not a tree', 'argument: path has a name out of form', 'cat-file -p exited with 1',
                      'x is missing'):
            with mock.patch.object(base_files, 'read_file', mock.Mock(return_value=(None, [found]))):
                got = project_rules.not_a_file('r', 'c' * 40, ['a/b.md'], 'run')
            self.assertEqual(len(got), 1, found)
            self.assertIn("the write path 'a/b.md' is not the path of a file that a session can write: " + found,
                          got[0])

    def test_the_words_of_base_files_that_are_matched(self):
        """TASK-388 AC3: the two findings of base_files that not_a_file takes as a file are its real words."""
        for data in (b'\xff', b'x' * (base_files.MAX_BYTES + 1)):
            oid = hashlib.sha1(b'blob %d\x00' % len(data) + data, usedforsecurity=False).hexdigest()
            with mock.patch.object(base_files, '_call', mock.Mock(return_value=data)):
                with self.assertRaises(base_files._Stop) as stop:
                    base_files._blob_text({'total': 0}, 'a.md', oid)
            with mock.patch.object(base_files, 'read_file', mock.Mock(return_value=(None, stop.exception.findings))):
                self.assertEqual(project_rules.not_a_file('r', 'c' * 40, ['a.md'], 'run'), [])

    def test_the_rules_as_the_start_check_gets_them(self):
        """TASK-388 AC4: each rule keeps its class and gets the write paths that it covers in the place of its patterns;
        one that covers none is left out; a path that no rule covers is named. A file at the root gets the class of the
        rule that names it, and a file named docs none by "docs/**". The check then gives each path its highest
        class."""
        def rules(*pairs):
            return [{'match': {'paths': list(p)}, 'risk': r} for p, r in pairs]
        given = rules((('docs/**', '*.md'), 'low'), (('main.py', 'app/**'), 'medium'), (('**/.claude/**',), 'critical'))
        out, found = project_rules.covering(given, ['main.py', 'README.md', 'app/x.md'])
        self.assertEqual(found, [])
        self.assertEqual(out, rules((('README.md', 'app/x.md'), 'low'), (('main.py', 'app/x.md'), 'medium')))
        self.assertEqual(given[0]['match']['paths'], ['docs/**', '*.md'])
        for path, bare in (('docs', True), ('docs/a', False), ('Docs/a', True), ('x.py', True), ('a/.claude/b', False)):
            out, found = project_rules.covering(given, [path])
            self.assertEqual((len(found), out == []), (int(bare), bare), path)
            self.assertEqual([repr(path) in f for f in found], [True] * len(found))
        out, _ = project_rules.covering(given, ['app/x.md', 'main.py'])
        inputs = {'contract': {'risk': 'low', 'write_set': {'paths': ['app/x.md', 'main.py']}}, 'risk_rules': out}
        self.assertEqual(resume_check._task_risk(inputs), ('medium', []))

    def test_a_write_path_at_the_root_after_the_start(self):
        """TASK-388 AC4, a limit that TASK-401 closes (its AC1; DEF-0254): README.md is one file for the start check,
        low here, and contracts/README.md alone is critical; the matcher alone takes the second as meant by the first,
        and neither scope_drift.holds, nor the judge of a session's writes, nor the capture of its change does."""
        text = 'parts: []\npolicy_version: v1\nrisk_rules:\n' + RULE % ('*.md', 'low')
        text = project_rules.rules_text(text)['text']
        given = [{'match': {'paths': r['match']}, 'risk': r['class']} for r in scope_reconcile.rules_from_policy(text)]
        for path, risk in (('README.md', 'low'), ('contracts/README.md', 'critical')):
            inputs = {'contract': {'risk': 'low', 'write_set': {'paths': [path]}},
                      'risk_rules': project_rules.covering(given, [path])[0]}
            self.assertEqual(resume_check._task_risk(inputs), (risk, []))
            self.assertTrue(governor.matches('README.md', path))
            self.assertEqual(scope_drift.holds('README.md', path, governor.matches), path == 'README.md')
            call = {'tool_name': 'Write', 'tool_input': {'file_path': 'C:\\p\\' + path, 'content': 'x'}}
            judged = claude_code.judge(call, 'C:\\p', 'TASK-100', ['README.md'], [], 'obs-1', 'a test')
            self.assertEqual(judged['verdict'], 'allow' if path == 'README.md' else 'refuse')
            found = capture_submit._scope([path], ['README.md'], [], '.' + 'aieos')
            self.assertEqual(found == [], path == 'README.md', found)

    def test_names_near_the_fixed_list_at_the_root(self):
        """TASK-388 AC4: a file at the root gets critical from the fixed list when its name stands there as written.
        In other letters, or as a short name of Windows, it gets the class of the project's own rule alone, here
        low, and a file named like a folder of the list is not covered by the rule on that folder (DEF-0271)."""
        text = 'parts: []\npolicy_version: v1\nrisk_rules:\n' + RULE % ('*.md', 'low')
        text = project_rules.rules_text(text)['text']
        given = [{'match': {'paths': r['match']}, 'risk': r['class']} for r in scope_reconcile.rules_from_policy(text)]
        for path, risk in (('CLAUDE.md', 'critical'), ('AGENTS.md', 'critical'), ('claude.md', 'low'),
                           ('agents.md', 'low'), ('CLAUDE~1.md', 'low'), ('contracts/a.md', 'critical'),
                           ('.claude', None), ('contracts', None)):
            out, found = project_rules.covering(given, [path])
            self.assertEqual((len(found), out == []), (int(risk is None), risk is None), path)
            if risk is not None:
                inputs = {'contract': {'risk': 'low', 'write_set': {'paths': [path]}}, 'risk_rules': out}
                self.assertEqual(resume_check._task_risk(inputs), (risk, []), path)

    def test_neither_place(self):
        """TASK-384 AC5: the message is given only when the fixed file or a folder above it is missing, and the rules
        that it tells to write are in the form."""
        fixed = scope_reconcile.POLICY_PATH
        for found in (['docs is missing'], ['docs/specs is missing'], [fixed + ' is missing']):
            words = project_rules.neither(found)
            self.assertTrue(words.startswith(project_rules.POLICY_FILE + ' states no risk rules; '), found)
        for found in (None, [], ['cat-file -p exited with 128'], [fixed + ' is a symbolic link'], ['src is missing']):
            self.assertIsNone(project_rules.neither(found), found)
        rule = '  - match: { paths: ["docs/**", "*.md"] }'
        for line in ('policy_version: v1', 'risk_rules:', rule, '    risk: low', 'parts: []'):
            self.assertIn(line, words)
        self.assertEqual(result('policy_version: v1\nrisk_rules:\n' + rule + '\n    risk: low\nparts: []\n'), 'present')


if __name__ == '__main__':
    unittest.main()
