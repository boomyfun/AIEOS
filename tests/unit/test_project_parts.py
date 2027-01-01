"""Unit tests of aieos_bootstrap.project_parts and of what project_rules does with it (task TASK-398; specification 2
section 7.3): the keys of the whole file, the one form of a project's parts, what is absent and what is refused, the
class that a mark gives, and the lines for the person. No test runs Git or writes a file; the only file read is this
repository's policy file, with pathlib's read_bytes."""

import pathlib
import unittest
from unittest import mock

from aieos_bootstrap import base_files, project_parts, project_rules, resume_check, scope_reconcile

ROOT = pathlib.Path(__file__).resolve().parents[2]
RULES = ('policy_version: v1\nrisk_rules:\n  - match: { paths: ["docs/**", "*.md"] }\n    risk: low\n'
         '  - match: { paths: ["**"] }\n    risk: medium\n')
NONE = 'parts: []\n'
OTHER = 'deferred_flow:\n  batch: 7\n  max_rise: 3\n'
SHOP = '''parts:
  - id: shop
    folder: "apps/shop"
    paths: ["apps/shop/**", "package.json"]
    languages: ["TypeScript"]
    tools: ["node 22.11.0", "npm 10.9.0"]
    tags: []
    prepare: ["npm", "ci"]
    build: ["npm", "run", "build"]
    test: ["npm", "test"]
    check: ["npm", "run", "lint"]
    start: ["npm", "start"]
  # a comment in between

  - id: pay
    folder: "apps/pay"
    paths: ["apps/pay/**", "docs/pay.md"]
    languages: ["Python", "SQL"]
    tools: ["python 3.14"]
    tags: ["payments", "crypto"]
    test: ["python", "-m", "unittest"]
'''
GAME = '''parts:
  - id: game-1
    folder: "."
    paths: ["**"]
    languages: ["C++", "Ti%sng"]
    tools: ["cmake 3.31", "Visual Studio Build Tools 2022"]
    tags: []
    build: ["cmake", "--build", "build", "--config", "Debug mode"]
''' % chr(0x1EBF)


def refusal(text):
    got = project_parts.parts_of(text)
    return got['findings'][0] if got['result'] == 'refused' and got['parts'] == [] else got


class TheForm(unittest.TestCase):
    def test_two_projects_of_unlike_kinds(self):
        """TASK-398 AC1: every key of a part is given as written, wherever the block stands in the file."""
        for block, ids in ((SHOP, ['shop', 'pay']), (GAME, ['game-1'])):
            for text in (block, RULES + OTHER + block, RULES + block + OTHER, block + RULES + OTHER):
                got = project_parts.parts_of(text)
                self.assertEqual((tuple(got), got['result'], got['findings']), (project_parts.KEYS, 'present', []))
                self.assertEqual([part['id'] for part in got['parts']], ids)
        shop, pay = project_parts.parts_of(SHOP)['parts']
        self.assertEqual(pay, {
            'id': 'pay', 'folder': 'apps/pay', 'paths': ['apps/pay/**', 'docs/pay.md'], 'languages': ['Python', 'SQL'],
            'tools': ['python 3.14'], 'tags': ['payments', 'crypto'], 'test': ['python', '-m', 'unittest']})
        self.assertEqual((shop['tags'], shop['start']), ([], ['npm', 'start']))
        self.assertEqual(project_parts.parts_of(GAME)['parts'][0]['languages'], ['C++', 'Ti%sng' % chr(0x1EBF)])
        for tool in ('cmake  3.31', 'a  b   1', 'Ti%sng  2' % chr(0x1EBF)):
            self.assertEqual(project_parts.parts_of(GAME.replace('cmake 3.31', tool))['parts'][0]['tools'][0], tool)

    def test_a_text_without_the_key_is_absent(self):
        """TASK-398 AC1: no key, each known key with a value or a comment behind it, a comment that names the word, the
        words in a value, and this repository's own file."""
        own = (ROOT / project_rules.POLICY_FILE).read_bytes().decode('utf-8')
        known = ''.join('%s: 1\n' % key for key in project_parts.KNOWN if key != 'parts')
        for text in ('', RULES, '# parts:\n', '  # tags: []\n', own, known, known.replace(': 1', ':'),
                     'adapters:\n  counterparts: 1\n  hashtags: 2\n  meta_tags: 3\n  html-tags: []\n',
                     'base_branch: "spare parts, none"\n',
                     'adapters: # a comment\n  - x: 1\n\n  # another\n', '# "name": the parts of it\nadapters:\n',
                     '# old: { tags: [], id: "pay" }\n', 'adapters:\r\n  - x: 1\r\n', 'adapters:   \n  x: 1\n',
                     'shell_allow:\n  |\n  *tags* and R&D\n  : none\n'):
            self.assertEqual(project_parts.parts_of(text),
                             {'result': 'absent', 'parts': [], 'findings': []}, text[:60])

    def test_a_declaration_in_comments_is_skipped(self):
        """TASK-398 AC1: a whole declaration behind comment signs is no declaration, alone and beside a real one."""
        noted = ''.join('# %s\n' % raw for raw in SHOP.split('\n'))
        self.assertEqual(project_parts.parts_of(noted), {'result': 'absent', 'parts': [], 'findings': []})
        for text in (noted + GAME, GAME + noted):
            self.assertEqual(project_parts.parts_of(text), project_parts.parts_of(GAME))

    def test_the_line_that_names_no_parts(self):
        """TASK-398 AC1: it gives no parts and is no silence, wherever it stands; nothing is moved in below it, and the
        block beside it is a second key."""
        want = {'result': 'present', 'parts': [], 'findings': []}
        for text in (NONE, RULES + NONE, NONE + RULES + OTHER, OTHER + '# x\n' + NONE + '\n  # y\n' + RULES, NONE[:-1]):
            self.assertEqual(project_parts.parts_of(text), want, text)
        self.assertIn('has its value on its own line', refusal(NONE + GAME[GAME.index('  - id'):]))
        for text in (NONE + GAME, GAME + NONE, NONE + NONE):
            self.assertIn('names the key parts a second time', refusal(text))
        for sign in ('\r', '\t', '\x07', '\x85', chr(0xFEFF), chr(0x2028)):
            self.assertIn('holds the sign U+%04X' % ord(sign), refusal(NONE + '# a' + sign + '\n'))

    def test_a_file_with_rules_says_which_parts_it_has(self):
        """TASK-398 AC2: rules without a line on parts are refused, and the message says what to write; so each
        declaration that stands in the value of another key or in a comment is refused with the file, whatever its
        writing. Beside a good line on parts it is not seen, a limit shown and not closed."""
        moved = ''.join('  %s\n' % raw if raw else '\n' for raw in SHOP.split('\n'))
        texts = ['', OTHER, '# parts: []\n', 'adapters:\n' + moved, OTHER + moved, moved.replace('parts:', 'part:')]
        texts = [RULES + text for text in texts[:5]] + ['adapters:\n' + texts[5] + RULES] + [
            RULES + 'adapters:\n  ' + raw + '\n' for raw in (
                "'TAGS' : []", 'x: { "parts": [] }', '? parts\n  : []', 'x: { "p%srts": [] }' % chr(0xE4),
                'x: { parts\n   : [] }', '{ x: "a\n  # b", parts: [{ id: z, tags: ["auth"] }] }',
                '%stags: ["auth"]' % chr(0x131), '- parts  : x', 'hashtags: 2', 'spare parts: none')]
        for text in texts:
            self.assertEqual(project_parts.parts_of(text)['result'], 'absent', text)
            got = project_rules.rules_text(text)
            self.assertEqual((got['result'], got['text'], len(got['findings'])), ('refused', None, 1), text)
            self.assertIn('does not say which parts the project has; write at the start of a line "parts: []"',
                          got['findings'][0])
            got = project_rules.rules_text(NONE + text)
            self.assertEqual((got['result'], got['parts']), ('present', []), text)

    def test_a_line_at_the_left_edge_holds_a_known_key(self):
        """TASK-398 AC1: each other first line, and each other later line that does not begin with a plain space, is
        refused with its number: a misspelt or unknown key, letters that only look right, quotes, signs and blanks of
        another kind before the key or behind it, an indented first line, and a key that is there twice; alone, with
        rules, and before and behind a real block."""
        letter, blanks = chr(0x430), [chr(c) for c in (9, 0xA0, 0x2003, 0x200B, 0x3000, 0xFEFF)]
        lines = ['part:', 'Parts:', 'PARTS:', 'Adapters:', 'POLICY_VERSION: v1', 'granted_Work: []', '"parts":',
                 "'parts':", 'parts :', 'parts', 'parts:x', 'x: 1', 'note: a',
                 'p%srts:' % letter, 'risk_rul%ss:' % chr(0x435), 'parts%s' % chr(0xFF1A), '- parts: []', '-parts:',
                 ', parts: []', '[parts: []]', '{parts: []}', '{ adapters: [] }', '? parts', '? adapters', ': x',
                 '&a parts:', '!!str parts:', '*k : []', '<<: *k', '%YAML 1.2', '---', '--- # x', '...', '- id: x',
                 '"p\\x61rts":', '}', '|', 'adapters:[]', 'adapters:\t[]', 'my_parts:', 'parts-x:', 'x: 1\0parts: []',
                 '\0# x', 'p\0a\0r\0t\0s\0:', 'parts:[]', 'parts: [ ]', 'parts:  []', 'parts: [] ', 'parts: [] # x',
                 'parts: []\t', 'parts: {}', 'parts: ~', 'parts: ', 'parts: # x', '"parts": []', 'Parts: []']
        lines += [blank + 'parts:' for blank in blanks] + ['parts%s:' % blank for blank in blanks] + [
            'parts:' + blank for blank in blanks] + [blank + '# x' for blank in blanks]
        for raw in lines:
            for before, after in (('', ''), (RULES, ''), ('# x\n\n' + OTHER, ''), (GAME, ''), ('', GAME),
                                  (RULES, GAME)):
                found = refusal(before + raw + '\n' + after)
                self.assertIs(type(found), str, (raw, before, after))
                self.assertTrue(found.startswith('line %d, %s, ' % (before.count('\n') + 1, ascii(raw[:60]))), found)
        for raw in (' adapters:', '  x: 1', ' parts:'):
            self.assertIn('does not begin with a key', refusal('# x\n' + raw + '\n'))
        for key in project_parts.KNOWN:
            self.assertIn('line 3, \'%s:\', names the key' % key, refusal('%s:\n# x\n%s:\n' % (key, key)))

    def test_a_whole_declaration_under_another_name(self):
        """TASK-398 AC1: the block of a real project with its key misspelt or disguised, whatever its other words are,
        and whatever begins it; the same in braces, and over a comment sign."""
        letter = chr(0x430)
        for key in ('part:', 'components:', 'p%srts:' % letter, 'pa%srts:' % chr(0x200B), '"p\\x61rts":', 'x:'):
            for tags in ('tags:', 'tag:', 't%sgs:' % letter, 'tags%s:' % chr(0xA0), 'tags%s' % chr(0xFF1A)):
                text = SHOP.replace('parts:', key).replace('tags:', tags)
                for whole in (text, RULES + text, GAME + text, text + GAME):
                    self.assertIn(ascii(key) + ', does not begin with a key', refusal(whole))
        for text in ('x: { y: "a\n  # b", ? "ta\\\n  gs" : ["auth"] }\n', 'x:\n  ? "ta\\\n\tgs"\n  : ["auth"]\n',
                     '{ x: "a\n# b", parts\n: [{ id: z, n: "c\n# d", tags\n: ["auth"] }] }\n',
                     'x: { parts: [{ id: z, t%sgs: ["auth"] }] }\n' % letter, 'x: &k parts\n*k :\n  - id: x\n'):
            for before in ('', RULES, GAME):
                self.assertIn('does not begin with a key', refusal(before + text))

    def test_a_value_on_the_line_of_its_key_ends_there(self):
        """TASK-398 AC1: nothing stands below a key that has its value beside it; a comment is no value."""
        for text, number, raw in (
                ('granted_work: [drafting]\n  part:\n', 2, '  part:'),
                ('granted_work: [drafting]\n# x\n\n  - x\n', 4, '  - x'), ('adapters: |\n  x\n', 2, '  x'),
                ('policy_version: v1\n  2\n', 2, '  2'), ('adapters: "a\n  b"\n', 2, '  b"')):
            for before, after in (('', ''), (GAME, ''), ('', GAME)):
                found = refusal(before + text + after)
                self.assertIn('has its value on its own line', found)
                self.assertTrue(found.startswith('line %d, %s, ' % (before.count('\n') + number, ascii(raw))), found)
        self.assertEqual(project_parts.parts_of('adapters: # x\n  - x\n')['result'], 'absent')

    def test_a_long_text_is_read_to_its_end(self):
        """TASK-398 AC1: a very long line gives its answer and hides no line behind it, and very many parts are
        read."""
        for text in ('tags ', '"', "' ", ' :', ' ', '#', '", ', '"' + ' ' * 99):
            for head in ('adapters: ', '# '):
                long = head + text * (400000 // len(text)) + '\n'
                self.assertEqual(project_parts.parts_of(long)['result'], 'absent')
                self.assertTrue(refusal(long + 'part:\n').startswith("line 2, 'part:', "))
        part = GAME[GAME.index('  - id'):]
        many = 'parts:\n' + ''.join(part.replace('game-1', 'g%d' % k) for k in range(20000))
        self.assertEqual(len(project_parts.parts_of(many)['parts']), 20000)

    def test_a_slip_in_writing_is_refused_and_never_absent(self):
        """TASK-398 AC1: each departure from the form of the block is refused, so no mark is lost without a word."""
        bad = {
            'a list with a block': SHOP.replace('parts:\n', 'parts: []\n'),
            'a comment behind': SHOP.replace('parts:\n', 'parts: # x\n'),
            'a blank behind': SHOP.replace('parts:\n', 'parts: \n'),
            'twice': SHOP + GAME, 'empty': 'parts:\n' + RULES, 'no id': 'parts:\n    folder: "."\n',
            'line ends': GAME.replace('\n', '\r\n'), 'a list after': GAME + '- id: x\n',
            'a tab in a text': GAME.replace('C++', 'C\t+'),
            'a mark of bytes inside': GAME.replace('C++', 'C' + chr(0xFEFF)),
            'a control character in a comment': GAME + '# a\x07\n', 'one before the parts': '# a\x07\n' + GAME,
            'a tab line': GAME.replace('    tags', '\t\n    tags'),
            'a line end inside': GAME.replace('C++', 'C' + chr(0x2028)),
            'marks before the first id': GAME.replace('parts:\n', 'parts:\n    tags: ["auth"]\n'),
            'nothing below': 'parts:\n', 'nothing below it before a key': 'parts:\nadapters:\n',
        }
        for name, text in bad.items():
            with self.subTest(name=name):
                self.assertIs(type(refusal(text)), str, refusal(text))
        self.assertIn('the line ends of Windows', refusal(bad['line ends']))
        for name in ('a comment behind', 'a blank behind'):
            self.assertIn('is neither "parts:" alone', refusal(bad[name]))

    def test_a_fault_before_the_first_part_or_of_a_sign_gives_its_line(self):
        """TASK-398 AC1: the line by its number and its letters, 60 at most, for a control character, a byte-order mark
        or a line end of another kind in a file with parts, for a first line below parts that begins no part, and for
        parts with nothing below it."""
        first = 'is not "  - id: <id>"'
        for text, number, letters, words in (
                (GAME.replace('\n', '\r\n'), 1, 'parts:', 'holds the sign U+000D'),
                (RULES + GAME.replace('C++', 'C\t+'), 11, '    languages: ["C\t+", "Ti%sng"]' % chr(0x1EBF), 'U+0009'),
                (GAME.replace('C++', 'C' + chr(0xFEFF)), 5, '    languages: ["C%s", "Ti%sng"]' % (
                    chr(0xFEFF), chr(0x1EBF)), 'holds the sign U+FEFF'),
                (GAME + '\n# a\x07\n', 10, '# a\x07', 'holds the sign U+0007'),
                (GAME + '# a\x7f\n', 9, '# a\x7f', 'holds the sign U+007F'),
                (GAME + '# a\x9f\n', 9, '# a\x9f', 'holds the sign U+009F'),
                ('# a\x07\n' + GAME, 1, '# a\x07', 'holds the sign U+0007'),
                ('# %s\x07\n' % ('a' * 99) + GAME, 1, '# ' + 'a' * 58, 'holds the sign U+0007'),
                (GAME.replace('Debug ', 'Debug%s ' % chr(0x2028)), 8,
                 '    build: ["cmake", "--build", "build", "--config", "Debug', 'holds the sign U+2028'),
                ('parts:\n', 1, 'parts:', 'has no part below it'),
                (RULES + 'parts:\n# x\n\n' + OTHER, 7, 'parts:', 'has no part below it'),
                ('parts:\n    folder: "."\n', 2, '    folder: "."', first),
                (GAME.replace('parts:\n', 'parts:\n# x\n    tags: ["auth"]\n'), 3, '    tags: ["auth"]', first),
                (RULES + GAME.replace('id: game-1', 'id: Game'), 8, '  - id: Game', first)):
            with self.subTest(number=number, letters=letters, words=words):
                found = refusal(text)
                self.assertIs(type(found), str)
                self.assertTrue(found.startswith('line %d, %s, ' % (number, ascii(letters))), found)
                self.assertIn(words, found)

    def test_a_fault_in_a_part_names_the_part(self):
        """TASK-398 AC1: the message names the part by its id and the key, mark or id at fault."""
        for old, new, words in (
                ('    tags: []\n', '', 'the part game-1 has no line tags'),
                ('    tags: []\n', '    # tags: []\n', 'the part game-1 has no line tags'),
                ('tags: []', 'tags: ["money"]', 'the value of tags in the part game-1 is out of form'),
                ('tags: []', 'tags: [auth]', 'the value of tags in the part game-1 is out of form'),
                ('tags: []', 'tags: ["auth", "auth"]', 'the mark auth of the part game-1 is there twice'),
                ('folder: "."', 'folder: "app*"', 'the value of folder in the part game-1 is out of form'),
                ('folder: "."', 'folder: "../x"', 'the value of folder in the part game-1 is out of form'),
                ('folder: "."', 'folder: "/x"', 'the value of folder in the part game-1 is out of form'),
                ('folder: "."', 'folder: "my app"',
                 'the value of folder in the part game-1 is out of form; its names are of letters a to z'),
                ('["**"]', '["../**"]',
                 'the value of paths in the part game-1 is out of form; its names are of letters a to z'),
                ('["**"]', '[]', 'the value of paths in the part game-1 is out of form'),
                ('cmake 3.31', 'cmake', 'the value of tools in the part game-1 is out of form'),
                ('cmake 3.31', 'cmake 3.31 ', 'the value of tools in the part game-1 is out of form'),
                ('cmake 3.31', ' cmake 3.31', 'the value of tools in the part game-1 is out of form'),
                ('    build: [', '    %s: [' % ('x' * 99),
                 "the part game-1 holds a line that is no key of a part: '    %s'" % ('x' * 56)),
                ('    build: [', '  - id: %s\n    build: [' % ('A' * 99),
                 "the line '  - id: %s', behind the part game-1, is not" % ('A' * 52)),
                ('Debug mode', 'a\\b', 'the value of build in the part game-1 is out of form'),
                ('Debug mode', ' a', 'the value of build in the part game-1 is out of form'),
                ('    build: [', '    test: ["x"]\n    build: [',
                 'the key test of the part game-1 is not in its order; build comes first'),
                ('    build: [', '    build: ["x"]\n    build: [',
                 'the key build of the part game-1 is there twice'),
                ('    tags: []\n', '    tags: []\n    tags: ["auth"]\n',
                 'the key tags of the part game-1 is there twice'),
                ('    build: [', '  - id: Pay_2\n    build: [',
                 "the line '  - id: Pay_2', behind the part game-1, is not"),
                ('    build: [', '    deploy: [', 'the part game-1 holds a line that is no key of a part'),
                ('    build: [', '      build: [', 'the part game-1 holds a line that is no key of a part'),
                ('"Debug mode"]\n', '"Debug mode"]\n    test: "make test"\n', 'the value of test in the part game-1'),
                ('"Debug mode"]\n', '"Debug mode"]\n    test: []\n', 'the value of test in the part game-1')):
            with self.subTest(new=new):
                self.assertEqual(GAME.count(old), 1)
                found = refusal(GAME.replace(old, new))
                self.assertTrue(type(found) is str and found.startswith(words), found)
        self.assertEqual(refusal(SHOP.replace('id: pay', 'id: shop')), 'two parts have the id shop')

    def test_a_text_that_is_none_is_refused(self):
        """TASK-398 AC1: parts_of raises nothing."""
        for text in (None, 3, b'parts:\n', b''):
            self.assertIs(type(refusal(text)), str)


class TheMark(unittest.TestCase):
    def classes(self, text, path):
        got = project_rules.rules_text(text)
        self.assertEqual((got['result'], got['findings']), ('present', []))
        rules = [{'match': {'paths': rule['match']}, 'class': rule['class']}
                 for rule in scope_reconcile.rules_from_policy(got['text'])]
        return [rule['class'] for rule in project_rules.covering(rules, [path])[0]]

    def test_a_mark_raises_a_class_and_lowers_none(self):
        """TASK-398 AC2: a rule, class high, for each marked part behind the project's own rules and before the floor's;
        the rules that a path had without the parts it still has."""
        text = RULES + SHOP
        self.assertEqual(self.classes(text, 'apps/pay/card.py'), ['medium', 'high'])
        self.assertEqual(self.classes(text, 'docs/pay.md'), ['low', 'medium', 'high'])
        self.assertEqual(self.classes(text, 'apps/shop/a.ts'), ['medium'])
        rules = scope_reconcile.rules_from_policy(project_rules.rules_text(text)['text'])
        self.assertEqual(rules[2], {'match': ['apps/pay/**', 'docs/pay.md'], 'class': 'high'})
        self.assertEqual(rules[:2] + rules[3:],
                         scope_reconcile.rules_from_policy(project_rules.rules_text(RULES + NONE)['text']))
        critical = text.replace('risk: medium', 'risk: critical')
        self.assertEqual(self.classes(critical, 'apps/pay/card.py'), ['critical', 'high'])

    def test_parts_without_a_mark_change_no_rule(self):
        """TASK-398 AC2: the text of the rules is then the one without the parts; the answer gives the parts."""
        plain, got = project_rules.rules_text(RULES + NONE), project_rules.rules_text(RULES + GAME)
        self.assertEqual((got['text'], plain['parts']), (plain['text'], []))
        self.assertEqual([part['id'] for part in got['parts']], ['game-1'])

    def test_parts_out_of_form_or_without_rules_are_refused(self):
        """TASK-398 AC2: never "absent", which would send a caller to the fixed file."""
        alone = 'it has a line on parts and states no risk rules; '
        for text, words in ((SHOP, alone), (GAME + OTHER, alone), (NONE, alone), (OTHER + NONE, alone),
                            (RULES + SHOP.replace('"crypto"', '"Crypto"'), 'the value of tags in the part pay'),
                            (RULES + SHOP.replace('parts:', 'Parts:'), 'line 7, ')):
            got = project_rules.rules_text(text)
            self.assertEqual((got['result'], got['text'], got['parts']), ('refused', None, []))
            self.assertTrue(got['findings'][0].startswith(project_rules.POLICY_FILE + ': ' + words), got['findings'])


class WhatIsTold(unittest.TestCase):
    def test_which_parts_have_a_mark(self):
        """TASK-398 AC3: the marks, that no part has one, or that the project names no parts."""
        told = project_parts.told
        self.assertEqual(told(project_parts.parts_of(SHOP)['parts']), [
            'policy: the part pay handles payments, crypto, so each of its files is at least high'])
        self.assertEqual(len(told(project_parts.parts_of(GAME)['parts'])), 1)
        self.assertIn('none of the 1 parts', told(project_parts.parts_of(GAME)['parts'])[0])
        self.assertIn('states that it names no parts', told([])[0])
        pay = project_parts.parts_of(SHOP)['parts'][1]
        most = project_parts.MAX_TOLD
        for count, last in ((most, 'the part pay handles'), (most + 3, '3 more parts')):
            lines = told([pay] * count)
            self.assertEqual(len(lines), min(count, most + 1))
            self.assertIn(last, lines[-1])

    def test_a_folder_that_is_not_there(self):
        """TASK-398 AC3: told with its part and not refused; the root is not looked up; a long list is cut."""
        def look(repo, commit, path, run=None):
            return None, ['%s is a tree, not a blob' % path if path == 'apps/shop' else '%s is missing' % path]
        parts = project_parts.parts_of(SHOP)['parts']
        with mock.patch.object(base_files, 'read_file', look):
            lines = project_rules.parts_told('repo', 'c' * 40, parts)
            self.assertEqual(lines[1:], ['policy: the folder "apps/pay" of the part pay was not found as a folder at '
                                         'the commit, its letters compared as they are written, or the look '
                                         'for it failed'])
            many = [dict(parts[1], id='p%d' % k) for k in range(project_rules.MAX_LINES + 3)]
            lines = project_rules.parts_told('repo', 'c' * 40, many)
            self.assertEqual(lines[-1], 'policy: 3 more parts name a folder that was not found')
            self.assertEqual(sum(' was not found as a folder ' in line for line in lines), project_rules.MAX_LINES)
        self.assertEqual(len(project_rules.parts_told('repo', 'c' * 40, project_parts.parts_of(GAME)['parts'])), 1)

    def test_a_pattern_names_its_part(self):
        """TASK-398 AC3: a pattern of a part that meets no file is told with the part, marked or not, and once; a rule
        of the project's own keeps its number; a pattern that is a folder alone is refused with the part."""
        got = project_rules.rules_text(RULES + SHOP)
        with mock.patch.object(project_rules, '_files', lambda *a: ['docs/a.txt', 'README.md', 'apps/shop/a.ts']):
            lines = project_rules.unmet('repo', 'c' * 40, got['text'], None, got['parts'])
        self.assertEqual([line.split(' names ')[0].split(' of ')[0] for line in lines],
                         ['policy: the part shop', 'policy: the part pay', 'policy: the part pay'])

        def read(repo, commit, path, run=None):
            if path == project_rules.POLICY_FILE:
                return {'text': RULES + SHOP.replace('apps/pay/**', 'apps/pay'), 'blob': 'b' * 40}, None
            return None, ['%s is a tree, not a blob' % path if path == 'apps/pay' else '%s is missing' % path]
        with mock.patch.object(base_files, 'read_file', read):
            found = project_rules.read('repo', 'c' * 40)
        self.assertEqual(found['result'], 'refused')
        self.assertIn('the part pay names the folder "apps/pay" alone', found['findings'][0])


class TheSharedForm(unittest.TestCase):
    def test_a_pattern_has_one_form(self):
        """TASK-398 AC1: the patterns of a part and of a rule have one form, which the start check can match."""
        self.assertIs(project_rules._PATTERN, project_parts.PATTERN)
        self.assertTrue(resume_check.meet('/apps/pay/**', '/apps/pay/card.py'))


if __name__ == '__main__':
    unittest.main()
