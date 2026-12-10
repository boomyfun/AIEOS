"""The limit on the rise of open deferred items, read at a base (task TASK-269; DEF-0158 task (iii) step 2;
amended by task TASK-270, DEF-0203, task TASK-272, DEF-0204, and task TASK-274, DEF-0206; specification 2 revision 30
section 7, the key ``deferred_flow``; specification 7 revision 29 section 3, "The flow limit").

``parse_flow_limit(text)`` PARSES a policy text and returns a mapping with exactly result, batch, max_rise and
findings: result "set" (the key is in the fixed form below and in range; batch and max_rise are its two values),
"default" (the text is a str that has no line naming the key ``deferred_flow``; batch 5, max_rise 0, no finding) or
"error" (the key is out of form or out of range, or the text is not a str; batch 5, max_rise 0 and the one finding
"deferred_flow: out of form"). It never raises an Exception.

``read_flow_limit(repo, base, run=None)`` composes the base read of claude_code_shell_allow.read_policy_text with
that parse and returns the same mapping, with a fourth result: "refused". The base read must answer with a dict of
exactly the keys result, text and findings, result one of present, absent or refused, text a str and findings a
list; any other answer gives refused with the one finding "read: result shape". A refused base read gives refused,
both defaults and the str findings of that read, passed through ("read: refused" when none of them is a str) and
never the out-of-form finding; an Exception gives refused with the finding "entry: <type name>". An absent policy
file reads as "default". The caller passes the commit at HEAD as base (specification 2 section 7 says the key is
read at HEAD); this module reads at the base it is given, through Git only, never the working tree. It never raises
an Exception.

The fixed form, quoted as FLOW_GRAMMAR (the specification leaves it to the task that builds the reader):
GRAMMAR BEGIN
(g1) the text is split on LF; a line is SKIPPED when it holds only ASCII spaces or its text after the leading ASCII
spaces starts with #; no other whitespace character skips a line;
(g2) a top-level line is a line whose first character is not a whitespace character (str.isspace, which also
accepts U+001C to U+001F and U+0085); the block is the lines after the one top-level line whose whole text is
exactly ``deferred_flow:`` up to the next top-level line that is not skipped; a comment line inside the block is
skipped and does not end it; a line led by a whitespace character other than the ASCII space, after the key line
and before the next top-level line, belongs to the block (g5 gives error); a line that names the key (g7) and is
not the one exact key line (a trailing space, an inline value, quotes, spaces before the colon, indentation, a CR)
gives error, as does a second exact key line (caught by the seen check); top-level lines of any other key are
ignored; no line that names the key gives default;
(g3) the block holds exactly two lines that are not skipped, in this order: ``  batch: N`` and ``  max_rise: N``,
two spaces, the key, ``: `` and the value; any other, missing, repeated or misordered line gives error;
(g4) N is ``0`` or a digit 1 to 9 followed by digits, and nothing after it (no sign, no leading zero, no point, no
quote, no space, no comment, no word such as true); batch must be from 1 to 1000 and max_rise from 0 to 100000,
else error;
(g5) a CR, a tab, any whitespace character other than the ASCII space or a character outside printable ASCII in a
line of the block gives error;
(g6) a line that is ``---`` or ``...`` (a bare marker, which has no text after it), or begins with ``--- `` or
``... ``, is a document marker; the text after the four characters of the others gives error when it names the key
(g7); a marker after any other line that is not skipped makes a text that holds the key line give error; a marker as
the first such line changes nothing;
(g7) a line NAMES THE KEY when its text before the first colon (the whole line when it has no colon), with the two
quote characters ``"`` and ``'`` and every character that is not a visible ASCII character removed and then any
leading ``{`` removed, is deferred_flow; or when its text after leading whitespace begins with ``{`` and the whole
line, with the same characters removed, holds deferred_flow anywhere; or when the text before the first colon,
split on whitespace, is two or more words of which the last, without the quote characters at its two ends, is
deferred_flow and every other begins with ``?``, ``&`` or ``!`` (a complex key, an anchor, a tag); or when the line
is top-level and the text before its first colon holds a character outside ASCII (the text after the four
characters of a document marker is not a top-level line); or when the text before the first colon of any line, after
leading whitespace, begins with a double quote and holds a backslash.
GRAMMAR END
One finding at most, whatever the number of faults. A text that is not a str gives error.

Stated limits:
- The specification's "a mapping" is read as this block form; the flow-map form is not read as a mapping, and a line
  that holds the key in one (an inline value included) gives error when it names the key (g7).
- A refused base read gives both defaults, as an out-of-form key does: nothing is blocked either way (specification
  2 section 7), so the limit is not read as failing closed.
- A nested key named deferred_flow on a line of its own, or such a line inside a block scalar of another key, names
  the key and gives error: a false finding with the defaults, never a block. A key nested in a flow map after another
  key (``x: {deferred_flow: 1}``) is not seen and gives default.
- A line led by a whitespace character other than the ASCII space after the key line and before the next top-level
  line belongs to the block and gives error, also after a complete block; str.isspace also accepts U+001C to U+001F
  and U+0085, so a line led by one of them is read so too. After another top-level key such a line is ignored.
- The name is looked for in every line that is not skipped (g7), so a false finding follows for a line that only
  looks like the key: a top-level text with a character outside ASCII before its first colon, a double-quoted text
  with a backslash before its first colon, a line led by ``{`` that holds the name anywhere (also inside a longer
  word or a value), a text that is the name only after the removal of every character that is not visible ASCII,
  and a document marker after other lines in a text that has the key line (a second document gives error). The brace
  clause and the double-quote clause of (g7) also apply to the text after a document marker (``--- {a:
  my_deferred_flow_x}`` and a double-quoted text with a backslash after a marker give error), and the non-ASCII
  clause does not (``--- café`` gives default). Further false findings that are stated and pinned:
  ``deferred_flow:x`` (a plain scalar in YAML), ``'deferred''_flow': 1``, a %YAML directive before the first marker,
  a line led by a no-break space after the block (YAML reads it as a separate top-level key; under (g2) it is not a
  top-level line), a colon-less top-level line with a character outside ASCII (``- café``), a repeated leading
  marker, and the splitting of str.split on a no-break space.
- What the line rule cannot see stays silent and gives default, and this is a general clause: any YAML form that (g7)
  does not name may stay silent, and the finding is advisory (specification 2 section 7). Named and pinned: the key
  given through an alias or a merge key, after another entry on a later line of a flow map written over several
  lines, after a verbatim tag that holds a colon (``!<tag:yaml.org,2002:str> deferred_flow:``), after an anchor or
  a shorthand tag that holds a colon (``&a:b deferred_flow:``), behind an anchor or a tag before a flow map
  (``&a {deferred_flow: 1}``, also after a document marker), a complex key with a trailing comment
  (``? deferred_flow # c``), a double-quoted spelling by an escape that does not begin the line, a look-alike letter
  in an indented key or in the text after a document marker, and a marker followed by a tab; a YAML reader may take
  the key there, so this reader is not a YAML reader.
- On the read path a CR, a tab or another control character anywhere in the policy file refuses the whole read
  before the grammar (a CRLF file included); those cases give error only when parse_flow_limit is called directly.
- A BaseException of the base read passes: the wording is "never raises an Exception".
- `aieos status` calls this module (through cli.py's helper and status_flow) and prints the finding; `aieos approve`
  calls it the same way and prints only the exceeded line (task TASK-277).

This module opens no file and starts no process except through claude_code_shell_allow.read_policy_text (which runs
git through gitread.run); parse_flow_limit starts none and keeps no state.
"""

import re

from aieos_bootstrap import claude_code_shell_allow

# A literal, not derived from __doc__ (python -OO drops docstrings); the tests compare it with the docstring's own text.
FLOW_GRAMMAR = """\
(g1) the text is split on LF; a line is SKIPPED when it holds only ASCII spaces or its text after the leading ASCII
spaces starts with #; no other whitespace character skips a line;
(g2) a top-level line is a line whose first character is not a whitespace character (str.isspace, which also
accepts U+001C to U+001F and U+0085); the block is the lines after the one top-level line whose whole text is
exactly ``deferred_flow:`` up to the next top-level line that is not skipped; a comment line inside the block is
skipped and does not end it; a line led by a whitespace character other than the ASCII space, after the key line
and before the next top-level line, belongs to the block (g5 gives error); a line that names the key (g7) and is
not the one exact key line (a trailing space, an inline value, quotes, spaces before the colon, indentation, a CR)
gives error, as does a second exact key line (caught by the seen check); top-level lines of any other key are
ignored; no line that names the key gives default;
(g3) the block holds exactly two lines that are not skipped, in this order: ``  batch: N`` and ``  max_rise: N``,
two spaces, the key, ``: `` and the value; any other, missing, repeated or misordered line gives error;
(g4) N is ``0`` or a digit 1 to 9 followed by digits, and nothing after it (no sign, no leading zero, no point, no
quote, no space, no comment, no word such as true); batch must be from 1 to 1000 and max_rise from 0 to 100000,
else error;
(g5) a CR, a tab, any whitespace character other than the ASCII space or a character outside printable ASCII in a
line of the block gives error;
(g6) a line that is ``---`` or ``...`` (a bare marker, which has no text after it), or begins with ``--- `` or
``... ``, is a document marker; the text after the four characters of the others gives error when it names the key
(g7); a marker after any other line that is not skipped makes a text that holds the key line give error; a marker as
the first such line changes nothing;
(g7) a line NAMES THE KEY when its text before the first colon (the whole line when it has no colon), with the two
quote characters ``"`` and ``'`` and every character that is not a visible ASCII character removed and then any
leading ``{`` removed, is deferred_flow; or when its text after leading whitespace begins with ``{`` and the whole
line, with the same characters removed, holds deferred_flow anywhere; or when the text before the first colon,
split on whitespace, is two or more words of which the last, without the quote characters at its two ends, is
deferred_flow and every other begins with ``?``, ``&`` or ``!`` (a complex key, an anchor, a tag); or when the line
is top-level and the text before its first colon holds a character outside ASCII (the text after the four
characters of a document marker is not a top-level line); or when the text before the first colon of any line, after
leading whitespace, begins with a double quote and holds a backslash."""

DEFAULT_BATCH = 5
DEFAULT_MAX_RISE = 0
FINDING = 'deferred_flow: out of form'
RESULT_KEYS = ('result', 'batch', 'max_rise', 'findings')

_KEY = 'deferred_flow:'
_NAME = 'deferred_flow'
_BATCH = '  batch: '
_MAX_RISE = '  max_rise: '
_NUMBER = re.compile('0|[1-9][0-9]*')
_PRINTABLE = re.compile('[ -~]*')
_READ = ('present', 'absent', 'refused')
_ANSWER = ('result', 'text', 'findings')


def _result(result, batch, max_rise, findings):
    return {'result': result, 'batch': batch, 'max_rise': max_rise, 'findings': list(findings)}


def _default():
    return _result('default', DEFAULT_BATCH, DEFAULT_MAX_RISE, [])


def _error():
    return _result('error', DEFAULT_BATCH, DEFAULT_MAX_RISE, [FINDING])


def _skipped(raw):
    return raw.strip(' ') == '' or raw.lstrip(' ').startswith('#')


def _visible(text):
    return ''.join(c for c in text if c not in '"\'' and '!' <= c <= '~')


def _names_key(raw, after_marker=False):
    head = raw.split(':', 1)[0]
    if _visible(head).lstrip('{') == _NAME:
        return True
    if raw.lstrip()[:1] == '{' and _NAME in _visible(raw):
        return True
    words = head.split()
    if len(words) > 1 and words[-1].strip('"\'') == _NAME and all(w[0] in '?&!' for w in words[:-1]):
        return True
    top = not after_marker and not raw[:1].isspace()
    return (top and not head.isascii()) or (head.lstrip().startswith('"') and '\\' in head)


def _marker(raw):
    return raw in ('---', '...') or raw.startswith(('--- ', '... '))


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
    block, seen, inside, later, started = [], False, False, False, False
    for raw in text.split('\n'):
        if _skipped(raw):
            continue
        if _marker(raw):
            if _names_key(raw[4:], True):
                return _error()
            later = later or started
            started, inside = True, False
            continue
        started = True
        if raw == _KEY:
            if seen:
                return _error()
            seen = inside = True
            continue
        if _names_key(raw):
            return _error()
        if not raw[:1].isspace():
            inside = False
            continue
        if inside:
            block.append(raw)
    if not seen:
        return _default()
    if later or len(block) != 2 or any(_PRINTABLE.fullmatch(line) is None for line in block):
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


def _shape_ok(got):
    return (type(got) is dict and set(got) == set(_ANSWER) and type(got['result']) is str and got['result'] in _READ
            and type(got['text']) is str and type(got['findings']) is list)


def read_flow_limit(repo, base, run=None):
    """The limit at a base commit: read_policy_text then parse_flow_limit (see the module docstring). run is the test
    seam, as in read_policy_text. Never raises an Exception."""
    try:
        got = claude_code_shell_allow.read_policy_text(repo, base, run)
        if not _shape_ok(got):
            return _refused(['read: result shape'])
        if got['result'] == 'present':
            return parse_flow_limit(got['text'])
        if got['result'] == 'absent':
            return _default()
        return _refused([x for x in got['findings'] if type(x) is str] or ['read: refused'])
    except Exception as e:
        return _refused(['entry: ' + type(e).__name__])
