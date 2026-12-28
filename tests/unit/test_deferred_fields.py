"""The fields of the deferred items (TASK-372; master plan section 6 points (5) (d) and (6) (e)): every file
docs/Deferred/DEF-*.md that is not closed says in its header whether it blocks v0.1, with a word of why, and when it is
scheduled, and says when it is resumed. The rule for a text is faults(), the rule for the names is misnamed(); the
samples show that each part refuses.

Limits: a push to main is reported, not stopped; whether a reason is true, or a task that is named exists, is not judged;
only words are compared, so "later" passes as a schedule, also for an item that blocks v0.1; a second line for a
field is not seen when its name holds another letter or an HTML tag, or no colon follows; two files with one number are
not looked for; a push of another branch that names no task runs no unit test."""

import re
import unittest
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[2] / 'docs' / 'Deferred'
CLOSED = ('done', 'dropped', 'closed')
OPEN = ('open', 'resumed', 'waiting-owner')
FIELDS = ('Status', 'Blocks v0.1', 'Scheduled in')
HIDDEN = re.compile(r'```|~~~|<!--')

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


def field(header, name):
    """The value of a field and its fault, one of them empty. A line counts as the field in any case and with any marks
    between and after the words of the name, up to a colon; it must be the only one and begin with "- <name>:"."""
    form = r'[\W_]*'.join(re.findall('[A-Za-z]+|[0-9]', name)) + r'[\W_]*:'
    lines = [line for line in header.splitlines() if re.search(form, line, re.IGNORECASE)]
    if len(lines) != 1:
        return '', '%s: %d lines' % (name, len(lines))
    if not lines[0].startswith('- %s:' % name):
        return '', '%s: another spelling' % name
    return lines[0][len('- %s:' % name):].strip(), ''


def faults(text):
    """The faults of the fields of one item, as a list of strings, up to the first step that finds one; the empty list when
    there is none. The other fields of a closed item are not read."""
    header = re.split(r'(?m)^## ', text, maxsplit=1)[0]
    if HIDDEN.search(header):
        return ['header: a code block or a comment']
    status, fault = field(header, 'Status')
    if fault:
        return [fault]
    word = re.match(r'[^\s(]*', status).group()
    if word in CLOSED:
        return []
    if word not in OPEN:
        return ['Status: not a known word']
    (blocks, first), (scheduled, second) = (field(header, name) for name in FIELDS[1:])
    if first or second:
        return [fault for fault in (first, second) if fault]
    found = []
    if not re.match(r'(yes|no) \(.*\w', blocks):
        found.append('Blocks v0.1: not yes (why) or no (why)')
    if not re.search(r'\w', scheduled):
        found.append('Scheduled in: empty')
    elif blocks.startswith('yes') and re.match(r'\W*(none|not\W+scheduled)\b', scheduled, re.IGNORECASE):
        found.append('Scheduled in: a blocking item names no task or milestone')
    part = re.search(r'(?m)^## Resume when *\n\s*[\w*`"(-][^\n]*\w', text)
    if not part or len(re.findall(r'(?im)^\W*#\W*resume when\b', text)) != 1:
        found.append('Resume when: missing, empty or twice')
    elif HIDDEN.search(text[:part.end()]):
        found.append('Resume when: a code block or a comment before or in it')
    return found


class DeferredFields(unittest.TestCase):
    maxDiff = None

    def test_every_item_of_the_folder_has_its_fields(self):
        wrong = {name: ['not the name of an item'] for name in misnamed(path.name for path in FOLDER.glob('*'))}
        paths = sorted(FOLDER.glob('DEF-*.md'))
        self.assertTrue(paths, 'no item found in %s' % FOLDER)
        wrong.update({path.name: found for path in paths if (found := faults(path.read_text(encoding='utf-8')))})
        self.assertEqual(wrong, {})

    def test_a_name_that_is_no_item_is_refused(self):
        wrong = ['DEF-272-a.md', 'DEF-0272.md', 'DEF-0272-a.txt', 'def-0272-a.md', 'DFE-0272-a.md', 'notes.md', 'old']
        self.assertEqual(misnamed(['DEF-0001-a-sample.md', 'README.md'] + wrong), wrong)

    def test_a_good_item_and_a_closed_one_pass(self):
        for status in ('open', 'resumed', 'waiting-owner', 'open (see Log)', 'done', 'dropped', 'closed (by a task)'):
            with self.subTest(status=status):
                self.assertEqual(faults(GOOD.replace('- Status: open', '- Status: ' + status)), [])
                old = faults('# DEF-1: an old item\n\n- Status: %s\n' % status)
                self.assertEqual(old, [] if status[0] in 'dc' else ['Blocks v0.1: 0 lines', 'Scheduled in: 0 lines'])

    def test_each_broken_item_is_refused(self):
        blocks, scheduled = '- Blocks v0.1: no (a reason)\n', '- Scheduled in: v0.2 or later (concept section 16)\n'
        yes, text = GOOD.replace(blocks, '- Blocks v0.1: yes (a reason)\n'), 'A task changes the file.\n'
        answer, resume = 'Blocks v0.1: not yes (why) or no (why)', 'Resume when: missing, empty or twice'
        no_task, unknown = 'Scheduled in: a blocking item names no task or milestone', 'Status: not a known word'
        hidden = 'Resume when: a code block or a comment before or in it'
        cases = {
            'no status': (GOOD.replace('- Status: open\n', ''), 'Status: 0 lines'),
            'two statuses': (GOOD.replace('- Status: open\n', '- Status: done\n* Status: open\n'), 'Status: 2 lines'),
            'an unknown status': (GOOD.replace('- Status: open', '- Status: paused'), unknown),
            'an empty status': (GOOD.replace('- Status: open', '- Status:'), unknown),
            'a status that only begins as a known one': (GOOD.replace('- Status: open', '- Status: done-later'), unknown),
            'an open item with a note and no Blocks': (
                GOOD.replace('- Status: open', '- Status: open (see Log)').replace(blocks, ''), 'Blocks v0.1: 0 lines'),
            'no Blocks': (GOOD.replace(blocks, ''), 'Blocks v0.1: 0 lines'),
            'two Blocks': (GOOD.replace(blocks, blocks * 2), 'Blocks v0.1: 2 lines'),
            'Blocks below the header': (GOOD.replace(blocks, '') + '\n' + blocks, 'Blocks v0.1: 0 lines'),
            'no Scheduled': (GOOD.replace(scheduled, ''), 'Scheduled in: 0 lines'),
            'two Scheduled': (GOOD.replace(scheduled, scheduled * 2), 'Scheduled in: 2 lines'),
            'an empty Scheduled': (GOOD.replace(scheduled, '- Scheduled in: \u200b\n'), 'Scheduled in: empty'),
            'fields in a code block': (GOOD.replace(blocks, '```\n' + blocks + '```\n'), 'header: a code block or a comment'),
            'fields in a comment': (GOOD.replace(blocks, '<!-- -->\n' + blocks), 'header: a code block or a comment'),
            'no Resume when': (GOOD.split('## Resume when')[0], resume),
            'two Resume when': (GOOD + '\n### Resume when\n' + text, resume),
            'Resume when in a code block': (GOOD.replace('## Resume when', '~~~\n## Resume when'), hidden),
            'Resume when with a comment': (GOOD.replace(text, '- <!-- a task -->\n'), hidden),
        }
        for line in ('', 'perhaps', 'none', 'no', 'yes', 'yes ()', 'yes or no (x)', 'no-one (x)'):
            cases['the answer "%s"' % line] = (GOOD.replace(blocks, '- Blocks v0.1: %s\n' % line), answer)
        for line in ('* Blocks v0.1:', '  - Blocks v0.1:', '- blocks v0.1:', '- **Blocks v0.1**:', '- Blocks  v0.1 :'):
            cases['twice, as "%s"' % line] = (GOOD.replace(blocks, blocks + line + ' yes (x)\n'), 'Blocks v0.1: 2 lines')
            cases['only as "%s"' % line] = (GOOD.replace(blocks, line + ' no (x)\n'), 'Blocks v0.1: another spelling')
        for line in ('none', 'Not scheduled; later', '(none)', 'not  scheduled'):
            cases['blocking and "%s"' % line] = (yes.replace(scheduled, '- Scheduled in: %s\n' % line), no_task)
        for line in ('', '\n## Log\n- a line\n', '### Log\n', ' ## Log\n', '<!-- a task -->\n', '\u200b\n'):
            cases['Resume when and then %r' % line] = (GOOD.replace(text, line), resume)
        for name, (item, fault) in cases.items():
            with self.subTest(name):
                self.assertNotEqual(item, GOOD)
                self.assertEqual(faults(item), [fault])
        self.assertEqual(faults(yes), [])


if __name__ == '__main__':
    unittest.main()
