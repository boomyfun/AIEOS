"""The limit on the rise of open deferred items, read at a base (task TASK-269; DEF-0158 task (iii) step 2;
specification 2 revision 29 section 7, the key ``deferred_flow``; specification 7 revision 27 section 3, "The flow
limit").

``parse_flow_limit(text)`` PARSES a policy text and returns a mapping with exactly result, batch, max_rise and
findings: result "set" (the key is in the fixed form below and in range; batch and max_rise are its two values),
"default" (the text is a str that has no ``deferred_flow:`` line; batch 5, max_rise 0, no finding) or "error" (the
key is out of form or out of range, or the text is not a str; batch 5, max_rise 0 and the one finding
"deferred_flow: out of form"). It never raises an Exception.

``read_flow_limit(repo, base, run=None)`` composes the base read of claude_code_shell_allow.read_policy_text with
that parse and returns the same mapping, with a fourth result: "refused" (the base read was refused; batch 5,
max_rise 0 and the findings of that read, passed through, and no out-of-form finding). An absent policy file reads
as "default". The caller passes the commit at HEAD as base (specification 2 section 7 says the key is read at HEAD);
this module reads at the base it is given, through Git only, never the working tree. It never raises an Exception.

The fixed form, quoted as FLOW_GRAMMAR (the specification leaves it to the task that builds the reader):
GRAMMAR BEGIN
(g1) the text is split on LF; a line is SKIPPED when it is blank (its strip is empty) or its lstrip starts with #;
(g2) a top-level line is a line whose first character is not a space; the block is the lines after the one
top-level line whose whole text is exactly ``deferred_flow:`` up to the next top-level line that is not skipped; a
comment line inside the block is skipped and does not end it; top-level lines of any other key are ignored; no
``deferred_flow:`` line gives default; a second ``deferred_flow:`` line, or a top-level line that begins with
``deferred_flow:`` and is not exactly that (a trailing space, an inline value), gives error;
(g3) the block holds exactly two lines that are not skipped, in this order: ``  batch: N`` and ``  max_rise: N``,
two spaces, the key, ``: `` and the value; any other, missing, repeated or misordered line gives error;
(g4) N is ``0`` or a digit 1 to 9 followed by digits, and nothing after it (no sign, no leading zero, no point, no
quote, no space, no comment, no word such as true); batch must be from 1 to 1000 and max_rise from 0 to 100000,
else error;
(g5) a CR, a tab or a character outside printable ASCII in a line of the block gives error.
GRAMMAR END
One finding at most, whatever the number of faults. A text that is not a str gives error.

Stated limits:
- The specification's "a mapping" is read as this block form; the flow-map form is not read.
- A refused base read gives both defaults, as an out-of-form key does: nothing is blocked either way (specification
  2 section 7), so the limit is not read as failing closed.
- Nothing calls this module yet: the status lines and the printing of the finding are a later task (TASK-270).

This module opens no file and starts no process except through claude_code_shell_allow.read_policy_text (which runs
git through gitread.run); parse_flow_limit starts none and keeps no state.
"""

import re

from aieos_bootstrap import claude_code_shell_allow

# A literal, not derived from __doc__ (python -OO drops docstrings); the tests compare it with the docstring's own text.
FLOW_GRAMMAR = """\
(g1) the text is split on LF; a line is SKIPPED when it is blank (its strip is empty) or its lstrip starts with #;
(g2) a top-level line is a line whose first character is not a space; the block is the lines after the one
top-level line whose whole text is exactly ``deferred_flow:`` up to the next top-level line that is not skipped; a
comment line inside the block is skipped and does not end it; top-level lines of any other key are ignored; no
``deferred_flow:`` line gives default; a second ``deferred_flow:`` line, or a top-level line that begins with
``deferred_flow:`` and is not exactly that (a trailing space, an inline value), gives error;
(g3) the block holds exactly two lines that are not skipped, in this order: ``  batch: N`` and ``  max_rise: N``,
two spaces, the key, ``: `` and the value; any other, missing, repeated or misordered line gives error;
(g4) N is ``0`` or a digit 1 to 9 followed by digits, and nothing after it (no sign, no leading zero, no point, no
quote, no space, no comment, no word such as true); batch must be from 1 to 1000 and max_rise from 0 to 100000,
else error;
(g5) a CR, a tab or a character outside printable ASCII in a line of the block gives error."""

DEFAULT_BATCH = 5
DEFAULT_MAX_RISE = 0
FINDING = 'deferred_flow: out of form'
RESULT_KEYS = ('result', 'batch', 'max_rise', 'findings')

_KEY = 'deferred_flow:'
_BATCH = '  batch: '
_MAX_RISE = '  max_rise: '
_NUMBER = re.compile('0|[1-9][0-9]*')
_PRINTABLE = re.compile('[ -~]*')
_READ = ('present', 'absent', 'refused')


def _result(result, batch, max_rise, findings):
    return {'result': result, 'batch': batch, 'max_rise': max_rise, 'findings': list(findings)}


def _default():
    return _result('default', DEFAULT_BATCH, DEFAULT_MAX_RISE, [])


def _error():
    return _result('error', DEFAULT_BATCH, DEFAULT_MAX_RISE, [FINDING])


def _skipped(raw):
    return raw.strip() == '' or raw.lstrip().startswith('#')


def _value(line, head, low, high):
    """The integer after head in line, or None when the line is out of form or the number is out of range."""
    if not line.startswith(head):
        return None
    rest = line[len(head):]
    if _NUMBER.fullmatch(rest) is None or len(rest) > 6:
        return None
    number = int(rest)
    return number if low <= number <= high else None


def _parse(text):
    if type(text) is not str:
        return _error()
    block, seen, inside = [], False, False
    for raw in text.split('\n'):
        if _skipped(raw):
            continue
        if not raw.startswith(' '):
            inside = False
            if raw.startswith(_KEY):
                if seen or raw != _KEY:
                    return _error()
                seen = inside = True
            continue
        if inside:
            block.append(raw)
    if not seen:
        return _default()
    if len(block) != 2 or any(_PRINTABLE.fullmatch(line) is None for line in block):
        return _error()
    batch = _value(block[0], _BATCH, 1, 1000)
    max_rise = _value(block[1], _MAX_RISE, 0, 100000)
    if batch is None or max_rise is None:
        return _error()
    return _result('set', batch, max_rise, [])


def parse_flow_limit(text):
    """The key deferred_flow of a policy text, in the fixed form of FLOW_GRAMMAR: a mapping with exactly result, batch,
    max_rise and findings (see the module docstring). Never raises an Exception."""
    try:
        return _parse(text)
    except Exception:
        return _error()


def _refused(findings):
    return _result('refused', DEFAULT_BATCH, DEFAULT_MAX_RISE, findings)


def read_flow_limit(repo, base, run=None):
    """The limit at a base commit: read_policy_text then parse_flow_limit (see the module docstring). run is the test
    seam, as in read_policy_text. Never raises an Exception."""
    try:
        got = claude_code_shell_allow.read_policy_text(repo, base, run)
        if type(got) is not dict or got.get('result') not in _READ or type(got.get('findings')) is not list:
            return _refused(['read: result shape'])
        if got['result'] == 'present':
            return parse_flow_limit(got.get('text'))
        if got['result'] == 'absent':
            return _default()
        return _refused([x for x in got['findings'] if type(x) is str] or ['read: refused'])
    except Exception as e:
        return _refused(['entry: ' + type(e).__name__])
