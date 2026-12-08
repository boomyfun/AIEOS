"""The command line of deferred items (task TASK-255; DEF-0158; specification 7 revision 26, section 3, the commands
that write: open, limit, drop and close). It imports the standard library (json, re) and this package's
deferred_item_record only; it reads no clock and no environment itself, starts no process and makes no network call.

``run(argv, environ, clock, record=None)`` returns (the exit code, the whole output). argv starts with the sub-command:
``open|limit|drop|close <item> --root <path> ...``; the flags of each:
  open   --title --why --resume-when --resolve-in --blocks-release true|false  [--path <path>]...
  limit  --title --why --task TASK-<digits>  [--path <path>]...
  drop   --why
  close  --commit <sha> --evidence <record id>
and, for every sub-command, [--json]. The item is DEF- and digits; each flag is given once (--path any number of times),
with a value that is not empty and does not start with "--". Any other argv is a wrong form: exit 2 and the usage text,
the recorder not called. Else, with any name of RUNTIME_VARS in environ (an empty value counts), exit 1 and the finding
RUNTIME_REFUSAL, the clock and the recorder not called. Else the clock is read once and the recorder is called once, as
deferred_item_record.record(root, item, value, now, commit=...) (commit is given for close only; record is that function
unless a caller passes another): done gives exit 0 and the record id, refused gives exit 1 and the reason and the
findings, and an answer out of the recorder's form, or a step that raises, gives exit 1 and one finding. The output is
text lines, or one JSON line with --json. It changes no task state.

Limits: the arguments are the caller's statement and are not checked here beyond their form; the recorder checks the
record. Nothing calls this module yet: the entry of the CLI, `list` and the status numbers are later steps.
"""
import json
import re

from aieos_bootstrap import deferred_item_record

RUNTIME_VARS = ('AIEOS_SESSION_ID', 'AIEOS_ROOT', 'AIEOS_BASE')
RUNTIME_REFUSAL = 'defer: refused inside a runtime (it writes; specification 7 section 3)'
OUT_OF_FORM = 'defer: the recorder gave an answer out of form'
USAGE = ('usage: defer open <item> --root <path> --title <text> --why <text> --resume-when <text> --resolve-in <text> '
         '--blocks-release <true|false> [--path <path>]... [--json]\n'
         '       defer limit <item> --root <path> --title <text> --why <text> --task <TASK-n> [--path <path>]... '
         '[--json]\n'
         '       defer drop <item> --root <path> --why <text> [--json]\n'
         '       defer close <item> --root <path> --commit <sha> --evidence <record id> [--json]\n')
_ITEM = re.compile(r'DEF-[0-9]+')
_TASK = re.compile(r'TASK-[0-9]+')
# The flags of each sub-command: the once-only flags that it needs, and the flag that may repeat.
_FLAGS = {
    'open': (('--title', '--why', '--resume-when', '--resolve-in', '--blocks-release'), '--path'),
    'limit': (('--title', '--why', '--task'), '--path'),
    'drop': (('--why',), None),
    'close': (('--commit', '--evidence'), None),
}


def in_runtime(environ):
    """True when any name of RUNTIME_VARS is in environ, '' counting as present; true when the test raises."""
    try:
        return any(name in environ for name in RUNTIME_VARS)
    except Exception:
        return True


def _parse(argv):
    """(the sub-command, the item, the root, as_json, the values by flag, the paths) for a well-formed argv, or None."""
    if type(argv) is not list or len(argv) < 2 or any(type(a) is not str for a in argv):
        return None
    sub, item, rest = argv[0], argv[1], argv[2:]
    if sub not in _FLAGS or _ITEM.fullmatch(item) is None:
        return None
    needs, many = _FLAGS[sub]
    root, as_json, values, paths, i = None, False, {}, [], 0
    while i < len(rest):
        flag = rest[i]
        if flag == '--json':
            if as_json:
                return None
            as_json, i = True, i + 1
            continue
        if flag not in needs and flag not in ('--root', many) or i + 1 >= len(rest):
            return None
        value = rest[i + 1]
        if not value or value.startswith('--'):
            return None
        if flag == '--root' and root is None:
            root = value
        elif flag == many:
            paths.append(value)
        elif flag in needs and flag not in values:
            values[flag] = value
        else:
            return None
        i += 2
    if root is None or set(values) != set(needs):
        return None
    if values.get('--blocks-release', 'true') not in ('true', 'false'):
        return None
    if '--task' in values and _TASK.fullmatch(values['--task']) is None:
        return None
    return sub, item, root, as_json, values, paths


def _value(sub, values, paths):
    """The value of the key deferred_item for the sub-command, and the commit (None except for close)."""
    if sub == 'open':
        return {'action': 'opened', 'title': values['--title'], 'why': values['--why'],
                'resume_when': values['--resume-when'], 'resolve_in': values['--resolve-in'],
                'blocks_release': values['--blocks-release'] == 'true', 'paths': list(paths)}, None
    if sub == 'limit':
        return {'action': 'accepted_limit', 'title': values['--title'], 'why': values['--why'],
                'task': values['--task'], 'paths': list(paths)}, None
    if sub == 'drop':
        return {'action': 'dropped', 'why': values['--why']}, None
    return {'action': 'closed', 'evidence': values['--evidence']}, values['--commit']


def _findings(texts, as_json):
    if as_json:
        return json.dumps({'findings': list(texts)}, sort_keys=True) + '\n'
    return ''.join('finding: %s\n' % text for text in texts)


def _none_or_str(value):
    return value is None or type(value) is str


def _in_form(answer):
    return (isinstance(answer, dict) and set(answer) == set(deferred_item_record.RESULT_KEYS)
            and answer['result'] in ('done', 'refused') and type(answer['findings']) is list
            and all(type(f) is str for f in answer['findings'])
            and all(_none_or_str(answer[k]) for k in ('reason', 'record_id', 'event_id')))


def run(argv, environ, clock, record=None):
    """(the exit code, the whole output); see the module docstring. Never raises an Exception."""
    try:
        return _run(argv, environ, clock, deferred_item_record.record if record is None else record)
    except Exception as exc:
        return 1, _findings(['defer: a step raised %s' % type(exc).__name__], False)


def _run(argv, environ, clock, record):
    parsed = _parse(argv)
    if parsed is None:
        return 2, USAGE
    sub, item, root, as_json, values, paths = parsed
    if in_runtime(environ):
        return 1, _findings([RUNTIME_REFUSAL], as_json)
    value, commit = _value(sub, values, paths)
    answer = record(root, item, value, clock(), commit=commit)
    if not _in_form(answer):
        return 1, _findings([OUT_OF_FORM], as_json)
    if answer['result'] != 'done':
        return 1, _findings(['defer %s: refused %s' % (sub, answer['reason'])] + answer['findings'], as_json)
    if as_json:
        return 0, json.dumps({'result': 'done', 'record_id': answer['record_id'], 'event_id': answer['event_id']},
                             sort_keys=True) + '\n'
    return 0, 'recorded %s of %s: record %s\n' % (sub, item, answer['record_id'])
