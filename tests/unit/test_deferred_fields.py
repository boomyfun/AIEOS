"""The fields of the deferred items (TASK-372; master plan section 6 points (5) (d) and (6) (e)): every file
docs/Deferred/DEF-*.md that is not closed says in its header whether it blocks v0.1, with a word of why, and when it is
scheduled, and says when it is resumed. The rule for a text is faults(), the rule for the names is misnamed(); the
samples show that each part refuses.

Limits: a push to main is reported, not stopped; whether a reason is true, or a task that is named exists, is not judged;
a push of another branch that names no task runs no unit test."""

import re
import unittest
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[2] / 'docs' / 'Deferred'
CLOSED = ('done', 'dropped', 'closed')
OPEN = ('open', 'resumed', 'waiting-owner')
FIELDS = ('Status', 'Blocks v0.1', 'Scheduled in')

GOOD = '''# DEF-9999: a sample

- Status: open
- Opened: 2026-12-29
- Blocks v0.1: no (a reason)
- Scheduled in: v0.2 or later (concept section 16)

## What
- Status: a line below the header is not a field

## Resume when
A task changes the file.
'''


def misnamed(names):
    """The names that are neither README.md nor of the form DEF-, four digits, "-", a slug of a-z, 0-9 and "-", and .md."""
    return [name for name in names if name != 'README.md' and not re.fullmatch(r'DEF-[0-9]{4}-[a-z0-9-]+\.md', name)]


def faults(text):
    """What is wrong with the fields of one item, as a list of strings; the empty list when nothing is."""
    header = re.split(r'(?m)^## ', text, maxsplit=1)[0]
    held = {name: re.findall(r'(?m)^- %s:(.*)$' % re.escape(name), header) for name in FIELDS}
    if len(held['Status']) != 1:
        return ['Status: %d lines' % len(held['Status'])]
    word = re.match(r'[^\s(]*', held['Status'][0].strip()).group()
    if word in CLOSED:
        return []
    if word not in OPEN:
        return ['Status: not a known word']
    found = ['%s: %d lines' % (name, len(held[name])) for name in FIELDS[1:] if len(held[name]) != 1]
    if found:
        return found
    blocks, scheduled = (held[name][0].strip() for name in FIELDS[1:])
    answer = re.match(r'(yes|no)\b(.*)', blocks)
    if not answer:
        found.append('Blocks v0.1: neither yes nor no')
    elif not re.search(r'\w', answer.group(2)):
        found.append('Blocks v0.1: no reason')
    if not scheduled:
        found.append('Scheduled in: empty')
    elif answer and answer.group(1) == 'yes' and re.match(r'(none|not scheduled)\b', scheduled, re.IGNORECASE):
        found.append('Scheduled in: a blocking item names no task or milestone')
    if not re.search(r'(?m)^## Resume when *\n+(?!## )[^\n]*\S', text):
        found.append('Resume when: missing or empty')
    return found


class DeferredFields(unittest.TestCase):
    def test_every_item_of_the_folder_has_its_fields(self):
        self.assertEqual(misnamed(sorted(path.name for path in FOLDER.glob('*'))), [])
        paths = sorted(FOLDER.glob('DEF-*.md'))
        self.assertTrue(paths, 'no item found in %s' % FOLDER)
        wrong = {path.name: found for path in paths if (found := faults(path.read_text(encoding='utf-8')))}
        self.assertEqual(wrong, {})

    def test_a_name_that_is_no_item_is_refused(self):
        wrong = ['DEF-272-a.md', 'DEF-0272.md', 'DEF-0272-a.txt', 'def-0272-a.md', 'DFE-0272-a.md', 'notes.md', 'old']
        self.assertEqual(misnamed(['DEF-0001-a-sample.md', 'README.md'] + wrong), wrong)

    def test_a_good_item_and_a_closed_one_pass(self):
        self.assertEqual(faults(GOOD), [])
        for status in ('done', 'dropped', 'closed (2026-12-02, by a task)', 'resumed', 'waiting-owner', 'open (see Log)'):
            with self.subTest(status=status):
                self.assertEqual(faults(GOOD.replace('- Status: open', '- Status: ' + status)), [])
        self.assertEqual(faults('# DEF-1: an old item\n\n- Status: done\n'), [])

    def test_each_broken_item_is_refused(self):
        blocks, scheduled = '- Blocks v0.1: no (a reason)\n', '- Scheduled in: v0.2 or later (concept section 16)\n'
        yes = GOOD.replace(blocks, '- Blocks v0.1: yes (a reason)\n')
        cases = {
            'no status': (GOOD.replace('- Status: open\n', ''), 'Status: 0 lines'),
            'two statuses': (GOOD.replace('- Status: open\n', '- Status: done\n- Status: open\n'), 'Status: 2 lines'),
            'an unknown status': (GOOD.replace('- Status: open', '- Status: paused'), 'Status: not a known word'),
            'an empty status': (GOOD.replace('- Status: open', '- Status:'), 'Status: not a known word'),
            'a status that only begins as a known one': (GOOD.replace('- Status: open', '- Status: done-later'),
                                                         'Status: not a known word'),
            'an open item with a note and no Blocks': (
                GOOD.replace('- Status: open', '- Status: open (see Log)').replace(blocks, ''), 'Blocks v0.1: 0 lines'),
            'no Blocks': (GOOD.replace(blocks, ''), 'Blocks v0.1: 0 lines'),
            'two Blocks': (GOOD.replace(blocks, blocks * 2), 'Blocks v0.1: 2 lines'),
            'an empty Blocks': (GOOD.replace(blocks, '- Blocks v0.1:\n'), 'Blocks v0.1: neither yes nor no'),
            'an open answer': (GOOD.replace(blocks, '- Blocks v0.1: perhaps\n'), 'Blocks v0.1: neither yes nor no'),
            'the answer none': (GOOD.replace(blocks, '- Blocks v0.1: none\n'), 'Blocks v0.1: neither yes nor no'),
            'a bare no': (GOOD.replace(blocks, '- Blocks v0.1: no\n'), 'Blocks v0.1: no reason'),
            'a bare yes': (GOOD.replace(blocks, '- Blocks v0.1: yes ()\n'), 'Blocks v0.1: no reason'),
            'Blocks below the header': (GOOD.replace(blocks, '') + '\n' + blocks, 'Blocks v0.1: 0 lines'),
            'no Scheduled': (GOOD.replace(scheduled, ''), 'Scheduled in: 0 lines'),
            'two Scheduled': (GOOD.replace(scheduled, scheduled * 2), 'Scheduled in: 2 lines'),
            'an empty Scheduled': (GOOD.replace(scheduled, '- Scheduled in: \n'), 'Scheduled in: empty'),
            'blocking and none': (yes.replace(scheduled, '- Scheduled in: none\n'),
                                  'Scheduled in: a blocking item names no task or milestone'),
            'blocking and not scheduled': (yes.replace(scheduled, '- Scheduled in: Not scheduled; later\n'),
                                           'Scheduled in: a blocking item names no task or milestone'),
            'no Resume when': (GOOD.split('## Resume when')[0], 'Resume when: missing or empty'),
            'an empty Resume when': (GOOD.replace('A task changes the file.\n', ''), 'Resume when: missing or empty'),
            'an empty Resume when before another part': (
                GOOD.replace('A task changes the file.\n', '\n## Log\n- a line\n'), 'Resume when: missing or empty'),
        }
        for name, (text, fault) in cases.items():
            with self.subTest(name):
                self.assertNotEqual(text, GOOD)
                self.assertEqual(faults(text), [fault])
        self.assertEqual(faults(yes), [])


if __name__ == '__main__':
    unittest.main()
