"""The parts that a project declares of itself: the key parts of its policy file, project.yaml in the project-state
directory (task TASK-398; specification 2 section 7.3). It reads a text and refuses; it reads no file, starts nothing,
runs no command that is declared and looks up no tool.

``parts_of(text)`` gives a mapping with exactly result, parts and findings:
- "present": the text is in the form below and says which parts the project has; parts is the list of them, empty for
  the line ``parts: []``, which says that the project names none;
- "absent": the text is in the form below and has no line on parts; project_rules refuses that where the file states
  risk rules of its own, so a declaration that is misspelt or in a wrong place is never passed over there;
- "refused": the text is not in the form; findings say why, with the number of the line and its first 60 signs, or with
  the id of the part where the fault lies in one. Two name neither: a value that is no text, and a fault of the reading
  itself, which no text is known to bring about.
It never raises an Exception. ``high_rules(parts)`` gives the two lines of a risk rule, class high, for each part with a
mark, in the form of the project's own rules; project_rules puts them behind those rules, so that each of its callers
gets them and a mark can only raise a class. ``told(parts)`` gives the lines for the person at a start, at most MAX_TOLD
of them on marked parts and then one with the number of the others.

The form of the whole file, by lines and not as YAML. It asks what each line is, and not what a strange line may hide:
(k1) the text is cut where str.splitlines cuts it, so at a line feed, a carriage return, U+0085, U+2028 and U+2029 too;
a line of plain spaces and a comment line, whose first sign after plain spaces is "#", are skipped;
(k2) the first line that is left, and each later one that does not begin with a plain space, holds one of the keys in
KNOWN as it is written there, at the start of the line, with ":" behind it and then nothing but plain spaces, or a
plain space and a value or a comment; each key stands there once;
(k3) below a key with a value on its own line no line begins with a plain space; plain spaces and a comment are no
value;
(k4) the key parts stands as ``parts:`` alone on its line, with the block below it, or as the line ``parts: []``; a
text that has it holds no control character but the line feed, no byte-order mark, no U+2028 and no U+2029.

The form of the block, the lines after ``parts:`` up to the next one of (k2):
(p1) each part begins with ``  - id: <id>``, the id of small letters, digits and single hyphens, none of them at its
start or end, each once in the file;
(p2) then, four spaces in, each on its own line as ``<key>: <value>``, with one plain space behind the colon and
nothing behind the value, and in this order: ``folder``, ``paths``, ``languages``, ``tools`` and ``tags``, all needed,
and then those of ``prepare``, ``build``, ``test``, ``check`` and ``start`` that the part has;
(p3) folder is ``"."``, the root of the project, or names with "/" between them as in a pattern, without "*"; paths is a
list of one pattern at least, in the form of the patterns of the risk rules; languages and tools are lists of texts,
each tool with its version behind the last space; tags is a list, empty or of auth, payments and crypto, each once; a
command is a list of its words, one at least, and not one text, since no shell reads it;
(p4) a text stands in double quotes, in any language, and holds no double quote, no backslash and no control character
and no space at its start or end, and is not empty; a list is ``[`` the texts with ``, `` between them ``]``.

Limits: what stands in the value of another key, on its line or below it, is that key's and is not looked at, so a
second declaration there, beside a good line on parts, is not seen and its marks count for nothing; a line at the left
edge is taken as it stands, also where YAML has it inside a quoted text or, behind one of the rarer signs of (k1), in a
comment; whether a mark is missing, a tool has that version or a command does what its key says is not seen; a key that
is new in the specification has to be added to KNOWN first, or a file that holds it is refused, so the project gets no
class and no start, this repository's own too; a word with a double quote or a backslash is written into a script of the
project's own; two parts may hold the same file, which then has the marks of both; a file that no part names is in no
part, and nothing here refuses it; a folder or a file whose name holds a sign other than the letters a to z, large or
small, digits, ".", "_" and "-" cannot be named here by that name, as in no risk rule, but a pattern such as "app/**" or
"my*app/**" takes it in; whether a folder is there is not seen here (project_rules.parts_told tells it); a part whose
words read as risk_rules or policy_version, such as the id risk-rules, or hold match with a colon behind it is refused
by project_rules, whose message does not name the part; the number of parts has no bound, and project_rules looks up
each folder but ".", and each pattern without "*", by reads of its own through Git, so a start and a run take longer
with each, and a Work Order whose task has a write path with neither "/" nor "*" takes longer with each such pattern.
"""

import re

KEYS = ('result', 'parts', 'findings')
KNOWN = ('policy_version', 'risk_rules', 'autonomy', 'default_profiles', 'auto_accept', 'adapters', 'granted_work',
         'shell_allow', 'parts', 'base_branch', 'module_roots', 'deferred_flow')  # specification 2 section 7
NAME = '(?:\\*\\*(?=[/"])|(?!\\.\\.?[/"])(?:\\*(?!\\*)|[A-Za-z0-9._-])+)'  # one name of a pattern
PATTERN = '"' + NAME + '(?:/' + NAME + ')*"'
TAGS = ('auth', 'payments', 'crypto')
NEEDED = ('folder', 'paths', 'languages', 'tools', 'tags')
COMMANDS = ('prepare', 'build', 'test', 'check', 'start')
MAX_TOLD = 20  # lines on marked parts at a start
_KEY = 'parts:'
_NONE = 'parts: []'
_TOP = re.compile('(' + '|'.join(KNOWN) + '):(?: (.*))?', re.DOTALL)
_TEXT = '"(?! )[^"\\\\]*[^"\\\\ ]"'
_ID = re.compile('  - id: ([a-z0-9]+(?:-[a-z0-9]+)*)')
_LINE = re.compile('    ([a-z]+): (.+)')
_PLAIN = '(?!\\.\\.?[/"])[A-Za-z0-9._-]+'
_FOLDER = re.compile('"\\."|"' + _PLAIN + '(?:/' + _PLAIN + ')*"')
_TOOL = '"(?! )[^"\\\\]* [^"\\\\ ]+"'
_TAG = '"(?:' + '|'.join(TAGS) + ')"'
_CONTROL = re.compile('[\\x00-\\x09\\x0b-\\x1f\\x7f-\\x9f\\ufeff\\u2028\\u2029]')
_LETTERS = '; its names are of letters a to z, digits, ".", "_" and "-", with "/" between them'


def _list(item, least):
    some = item + '(?:, ' + item + ')*'
    return re.compile('\\[' + ('(?:' + some + ')?' if least == 0 else some) + '\\]')


_FORMS = dict({key: _list(_TEXT, 1) for key in COMMANDS}, folder=_FOLDER, paths=_list(PATTERN, 1),
              languages=_list(_TEXT, 0), tools=_list(_TOOL, 0), tags=_list(_TAG, 0))


class _Bad(Exception):
    pass


def _texts(value):
    return re.findall('"([^"]*)"', value)


def _twice(values):
    """The first value that stands a second time, or None."""
    seen = set()
    return next((value for value in values if value in seen or seen.add(value)), None)


def _part(lines):
    """One part from its lines, the first its id line."""
    part, keys = {'id': _ID.fullmatch(lines[0]).group(1)}, []
    for raw in lines[1:]:
        found = _LINE.fullmatch(raw)
        if raw.startswith('  - '):
            raise _Bad('the line %a, behind the part %s, is not "  - id: <id>"' % (raw[:60], part['id']))
        key = found.group(1) if found is not None else None
        if key not in _FORMS:
            raise _Bad('the part %s holds a line that is no key of a part: %a' % (part['id'], raw[:60]))
        if _FORMS[key].fullmatch(found.group(2)) is None:
            raise _Bad('the value of %s in the part %s is out of form%s' % (
                key, part['id'], _LETTERS if key in ('folder', 'paths') else ''))
        keys.append(key)
        part[key] = _texts(found.group(2)) if key != 'folder' else _texts(found.group(2))[0]
    missing = [key for key in NEEDED if key not in keys]
    if missing:
        raise _Bad('the part %s has no line %s' % (part['id'], missing[0]))
    if _twice(keys) is not None:
        raise _Bad('the key %s of the part %s is there twice' % (_twice(keys), part['id']))
    for key, wanted in zip(keys, [key for key in NEEDED + COMMANDS if key in keys]):
        if key != wanted:
            raise _Bad('the key %s of the part %s is not in its order; %s comes first' % (key, part['id'], wanted))
    if _twice(part['tags']) is not None:
        raise _Bad('the mark %s of the part %s is there twice' % (_twice(part['tags']), part['id']))
    return part


def _top(lines):
    """Judges the numbered lines by (k2), (k3) and the first half of (k4)."""
    seen, valued = set(), False
    for number, raw in lines:
        where = 'line %d, %s, ' % (number, ascii(raw[:60]))  # a letter that only looks right is shown as a code
        if seen and raw.startswith(' '):
            if valued:
                raise _Bad(where + 'begins with a space, but the key above it has its value on its own line')
            continue
        found = _TOP.fullmatch(raw)
        if found is None:
            raise _Bad(where + 'does not begin with a key that AIEOS knows: the key is misspelt, in quotes, behind '
                       'another sign, without its colon and a space behind that, or unknown; the keys are '
                       + ', '.join(KNOWN))
        key, value = found.group(1), (found.group(2) or '').strip(' ')
        if key in seen:
            raise _Bad(where + 'names the key %s a second time' % key)
        if key + ':' == _KEY and raw not in (_KEY, _NONE):
            raise _Bad(where + 'is neither "parts:" alone, with the parts below it, nor "parts: []", which says that '
                       'the project names none')
        seen.add(key)
        valued = value != '' and not value.startswith('#')


def _parse(text):
    if type(text) is not str:
        raise _Bad('it is no text')
    lines = [(number, raw) for number, raw in enumerate(text.splitlines(), 1)
             if raw.strip(' ') and not raw.lstrip(' ').startswith('#')]
    _top(lines)
    plain = [raw for _, raw in lines]
    if _KEY not in plain and _NONE not in plain:
        return None
    sign = _CONTROL.search(text)
    if sign is not None:
        number = len(text[:sign.end()].splitlines())
        raise _Bad('line %d, %s, holds the sign U+%04X, and a file with the key parts holds no control character and '
                   'no byte-order mark; the line ends of Windows are such signs, so save the file with line feeds alone'
                   % (number, ascii(text.splitlines()[number - 1][:60]), ord(sign.group())))
    if _NONE in plain:
        return []
    start = plain.index(_KEY) + 1
    end = next((k for k in range(start, len(plain)) if not plain[k].startswith(' ')), len(plain))
    block = plain[start:end]
    heads = [k for k, raw in enumerate(block) if _ID.fullmatch(raw) is not None]
    if not heads or heads[0] != 0:
        number, raw = (lines[start:end] or [lines[start - 1]])[0]
        raise _Bad('line %d, %s, %s' % (
            number, ascii(raw[:60]),
            'is not "  - id: <id>", with which the first part begins' if block else 'has no part below it'))
    parts = [_part(block[a:b]) for a, b in zip(heads, heads[1:] + [len(block)])]
    twice = _twice([part['id'] for part in parts])
    if twice is not None:
        raise _Bad('two parts have the id %s' % twice)
    return parts


def parts_of(text):
    """The parts that a policy file's text declares; see the module docstring."""
    try:
        parts = _parse(text)
        return {'result': 'absent' if parts is None else 'present', 'parts': parts or [], 'findings': []}
    except _Bad as bad:
        return {'result': 'refused', 'parts': [], 'findings': [str(bad)]}
    except Exception as exc:
        return {'result': 'refused', 'parts': [], 'findings': ['reading the parts raised %s' % type(exc).__name__]}


def high_rules(parts):
    """The lines of one risk rule, class high, for each part with a mark."""
    return [line for part in parts if part['tags'] for line in (
        '  - match: { paths: [%s] }' % ', '.join('"%s"' % p for p in part['paths']), '    risk: high')]


def told(parts):
    """The lines for the person at a start: what is marked, or that nothing is."""
    if not parts:
        return ['policy: the project states that it names no parts, so nothing says which of its files handle '
                'passwords, payments or encryption; only its risk rules guard them']
    marked = ['policy: the part %s handles %s, so each of its files is at least high' % (p['id'], ', '.join(p['tags']))
              for p in parts if p['tags']]
    if len(marked) > MAX_TOLD:
        marked[MAX_TOLD:] = ['policy: %d more parts are marked, so each of their files is at least high'
                             % (len(marked) - MAX_TOLD)]
    return marked or ['policy: none of the %d parts that the project declares is marked as handling passwords, '
                      'payments or encryption; nothing here checks that' % len(parts)]
