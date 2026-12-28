"""The fields of the deferred items (TASK-372; master plan section 6 points (5) (d) and (6) (e)): every file
docs/Deferred/DEF-*.md that is not closed says in its header whether it blocks v0.1, with a word of why, and when it is
scheduled, and says when it is resumed. The rule for a text is faults(), the rule for the names is misnamed(); the
samples show that each part refuses.

The header, above the first line that begins with "## ", is read strictly: its first line is the title, "# DEF-", four
digits, ": " and text; below it a line is empty, or a field of the README's template in its spelling, or begins with two
spaces and a word, but not with a field's name and a colon. In an item that is not closed no code block or comment stands
above the text of "Resume when".

Limits: a push to main is reported, not stopped; what a value or the text under "Resume when" says is not judged, so
"later" passes as a schedule, also for an item that blocks v0.1, and so does a second answer inside the line of the first
or inside a line that goes on with it; markup that only a renderer would hide or show as a heading is read as text; a closed item
may also hold indented list lines; two files with one number are not looked for; a push of another branch that names no
task runs no unit test."""

import re
import unittest
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[2] / 'docs' / 'Deferred'
CLOSED = ('done', 'dropped', 'closed')
OPEN = ('open', 'resumed', 'waiting-owner')
NAME = r'(Status|Opened|Deferred by|Decision group|Blocks v0\.1|Scheduled in)'
FIELD = re.compile('- ' + NAME + r':(?: (.*))?')
MORE = re.compile('  (?!(?i:' + NAME + r')\W*:)\w')

STRANGE = 'header: no title in the first line, or a line that is no field'
ANSWER = 'Blocks v0.1: not yes (why) or no (why)'
NO_TASK = 'Scheduled in: a blocking item names no task or milestone'
RESUME = 'Resume when: missing, twice or without text'
HIDDEN = 'Resume when: a code block or a comment above its text'

GOOD = '''# DEF-9999: a sample, status: good

- Status: open
- Opened: 2026-12-29 (by a session whose note
  goes on here)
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
    """The faults of the fields of one item, as a list of strings, up to the first step that finds one; the empty list when
    there is none. The other fields of a closed item are not read."""
    title, *header = re.split(r'(?m)^## ', text, maxsplit=1)[0].split('\n')
    held = {'Status': [], 'Blocks v0.1': [], 'Scheduled in': []}
    strange = [] if re.match(r'# DEF-[0-9]{4}: \S', title) else ['no title']
    for line in header:
        field = FIELD.fullmatch(line)
        if field:
            held.setdefault(field.group(1), []).append((field.group(2) or '').strip())
        elif line and not MORE.match(line):
            strange.append(line)
    if len(held['Status']) != 1:
        return ['Status: %d lines' % len(held['Status'])]
    word = re.match(r'[^\s(]*', held['Status'][0]).group()
    if word in CLOSED:
        return [STRANGE] if any(not line.startswith('  - ') for line in strange) else []
    if word not in OPEN:
        return ['Status: not a known word']
    found = ['%s: %d lines' % (name, len(lines)) for name, lines in held.items() if len(lines) != 1]
    if strange or found:
        return [STRANGE] * bool(strange) + found
    blocks, scheduled = held['Blocks v0.1'][0], held['Scheduled in'][0]
    if not re.match(r'(yes|no) \([^)]*[^\W_]', blocks):
        found.append(ANSWER)
    if not re.search(r'[^\W_]', scheduled):
        found.append('Scheduled in: empty')
    elif blocks.startswith('yes') and re.match(r'[\W_]*(none|not[\W_]+scheduled)(?![^\W_])', scheduled, re.IGNORECASE):
        found.append(NO_TASK)
    part = re.search(r'(?m)^## Resume when *\n\s*(?![\s#<])[^\n]*[^\W_]', text)
    if not part or len(re.findall(r'(?im)^[\W\d_]*#[\W\d_]*resume[\W_]+when\b', text)) != 1:
        found.append(RESUME)
    elif re.search(r'```|~~~|<!--', text[:part.end()]):
        found.append(HIDDEN)
    return found


class DeferredFields(unittest.TestCase):
    maxDiff = None

    def test_every_item_of_the_folder_has_its_fields(self):
        wrong = {name: ['not the name of an item'] for name in misnamed(path.name for path in FOLDER.glob('*'))}
        paths = sorted(FOLDER.glob('DEF-*.md'))
        self.assertTrue(paths, 'no item found in %s' % FOLDER)
        for path in paths:
            if found := faults(path.read_text(encoding='utf-8')):
                wrong[path.name] = wrong.get(path.name, []) + found
        self.assertEqual(wrong, {})

    def test_a_name_that_is_no_item_is_refused(self):
        wrong = ['DEF-272-a.md', 'DEF-0272.md', 'DEF-0272-a.txt', 'def-0272-a.md', 'DFE-0272-a.md', 'notes.md', 'old']
        self.assertEqual(misnamed(['DEF-0001-a-sample.md', 'README.md'] + wrong), wrong)

    def test_the_status_decides_which_fields_an_item_needs(self):
        for status in ('open', 'resumed', 'waiting-owner', 'open (see Log)', 'done', 'dropped', 'closed (by a task)'):
            with self.subTest(status=status):
                self.assertEqual(faults(GOOD.replace('- Status: open', '- Status: ' + status)), [])
                old, closed = '# DEF-0001: an old item\n\n- Status: %s\n' % status, status[0] in 'dc'
                self.assertEqual(faults(old), [] if closed else ['Blocks v0.1: 0 lines', 'Scheduled in: 0 lines'])
                self.assertEqual(faults(old + '  - a list line\n') == [], closed)
                self.assertIn(STRANGE, faults(old + '* Status: open\n'))

    def test_each_broken_item_is_refused(self):
        title, status, blocks, scheduled, text = [GOOD.split('\n')[n] + '\n' for n in (0, 2, 5, 6, 12)]
        yes, wait = GOOD.replace(blocks, '- Blocks v0.1: yes (a reason)\n'), '## Resume when\n'
        cases = {('an open item with a note and no Blocks', 'Blocks v0.1: 0 lines'):
                 GOOD.replace(blocks, '').replace('- Status: open', '- Status: open (see Log)'),
                 ('done and then open', 'Status: 2 lines'): GOOD.replace(status, '- Status: done\n' + status)}
        for line, name in ((status, 'Status'), (blocks, 'Blocks v0.1'), (scheduled, 'Scheduled in')):
            cases['no ' + name, name + ': 0 lines'] = GOOD.replace(line, '')
            cases['two ' + name, name + ': 2 lines'] = GOOD.replace(line, line * 2)
            cases[name + ' below the header', name + ': 0 lines'] = GOOD.replace(line, '') + '\n' + line
            for form in ('* %s: x', '  %s: x', '  - %s: x', '-  %s: x', '- **%s**: x', '- %s : x', '- %s:x', '- %s (new): x', '- %s\n  : x'):
                cases['also ' + form % name, STRANGE] = GOOD.replace(line, line + form % name + '\n')
            cases['also in place of the title ' + name, STRANGE] = GOOD.replace(title, line)
            cases['also in small letters ' + name, STRANGE] = GOOD.replace(line, line + line.lower())
            cases[name + ' in a code block', STRANGE] = GOOD.replace(line, '```\n' + line + '```\n')
            cases[name + ' in a comment', STRANGE] = GOOD.replace(line, '<!--\n' + line + '-->\n')
        for value in ('', 'paused', 'done-later', 'Open'):
            cases['the status "%s"' % value, 'Status: not a known word'] = GOOD.replace(status, '- Status: %s\n' % value)
        for value in ('', 'perhaps', 'none', 'no', 'yes', 'yes ()', 'no () x', 'yes or no (x)', 'no-one (x)'):
            cases['the answer "%s"' % value, ANSWER] = GOOD.replace(blocks, '- Blocks v0.1: %s\n' % value)
        for value in ('', '-', '___', '\u200b'):
            cases['the schedule %r' % value, 'Scheduled in: empty'] = GOOD.replace(scheduled, '- Scheduled in: %s\n' % value)
        for value in ('none', 'Not scheduled; later', '(none)', '_none_', 'not  scheduled'):
            cases['blocking and "%s"' % value, NO_TASK] = yes.replace(scheduled, '- Scheduled in: %s\n' % value)
        for value in ('', '\n## Log\n- a line\n', '### Log\n', ' ## Log\n', '<!-- a task -->\n', '\u200b\n', text + '# 2. resume when\n'):
            cases['Resume when, then %r' % value, RESUME] = GOOD.replace(text, value)
        cases['no Resume when', RESUME] = GOOD.replace(wait, '')
        for mark in ('```\n', '~~~\n', '<!--\n'):
            cases['Resume when below ' + mark, HIDDEN] = GOOD.replace(wait, mark + wait)
        for (name, fault), item in cases.items():
            with self.subTest(name):
                self.assertNotEqual(item, GOOD)
                self.assertEqual(faults(item), [fault])
        self.assertEqual(faults(yes), [])


if __name__ == '__main__':
    unittest.main()
