"""A project's own risk rules, read from its policy file, project.yaml in the project-state directory (task TASK-383;
DEF-0271; specification 2 section 7: the keys policy_version and risk_rules; specification 7 section 3: for a product
project the rules are those of its own project.yaml). It reads and refuses; it classes nothing and writes nothing.

``read(repo, commit, run=None)`` reads the policy file at the commit through base_files.read_file (Git's object store,
never the working tree) and gives a mapping with exactly result, blob, text and findings:
- "present": the file holds its own rules in the one form below; blob is the file's blob id and text the rules' text;
- "absent": there is no project-state directory, no policy file in it, or a policy file that names none of the two keys;
- "refused": the file was not read, or it names one of the two keys and is not in the form; findings say why.
``rules_text(text)`` does the same for a text, without blob. Neither raises an Exception.

What a caller does with "absent" is the caller's: the two that exist, resume_log_inputs and launcher.run_task, then read
the fixed file of gov-AIEOS (scope_reconcile.POLICY_PATH) as before this task, so nothing changes for the self-build,
whose policy file names neither key, and a project that has neither file gets what it got before: no inputs from the
first, no class from the second. "Refused" is never read as "absent": a file that means to state rules and fails the
form does not send a caller to another file.

The text given for "present" is the project's own lines put into the form that the present readers of the rules take
(a section "## 3. The rules" with one yaml block: scope_reconcile.rules_from_policy and policy_block), so the rules of
every project go through the same parser. The form, by lines and not as YAML; a line of blanks and a comment line, whose
first character after its blanks is #, are skipped, but a comment line is read for names and escapes too when it holds
a quote mark with , : ] or } behind it, since it can be the end of a quoted text with a key after it:
(r1) no control character but the line feed, no U+FEFF, U+2028 or U+2029 in the text; in a text that holds one, every
line is read for names, comment lines too, since what ends a comment there is not certain, and zero characters are left
out first, since a text of two bytes a letter has one beside each letter;
(r2) exactly one line ``risk_rules:`` and exactly one line ``policy_version: v<number>``, the number with no leading 0,
and the line after that one does not begin with a space, since it would go on with the version. A key counts as named
when its letters stand one after the other in the lines that are read, in any case, whatever stands between them:
blanks, quotes, marks, line breaks. Outside the lines of (r4) each key is named once, by its line; so another spelling,
a quoted, an indented, a split or a repeated key, a "?" before it, a value on its line and one inside { } are refused;
(r3) in a file that names a key no line that is read holds an escape (a backslash, then x, u or U and a hexadecimal
digit); so that an escape hides no key, the letters are counted with each whole escape read as its character; one above
U+FFFFF stands for no letter and is counted as it is written;
(r4) the rules are the lines after ``risk_rules:`` up to the next line that begins with no space and is no comment, in
pairs of exactly ``  - match: { paths: ["<pattern>", ...] }`` and ``    risk: <low, medium, high or critical>``, one
pair at least. A pattern has the form of point 6 of section 2 of gov-AIEOS's rules: names of letters a to z in either
case, digits, ".", "_", "-" and "*", with "/" between them; "**" only as a whole name; no name is empty, "." or "..".
So "/app/**", "./app/**" and "app/", which would match no file, are refused. So that a rule out of its place is seen,
that next line begins with a letter a to z, in either case, or with _, and no line outside the rules, comment lines left
out of account, holds match, in any case, with a colon behind it. A rule by component tags is refused: the present
parser reads tags as src/** and tests/**, which is gov-AIEOS's own layout, and no reader knows the components of
another project.

Limits: a pattern is judged by its form and not against the project's files, so one that matches no file is not
reported: a misspelt folder, or the name of a folder alone ("app" matches files of that name, not what is below a folder
app); no reader takes a list of non-task paths from a project's policy file; the evaluation, scope drift and its review
still read the fixed file only (DEF-0271); a policy file under another name or in another case of its name is a missing
one; a file is judged by its lines and letters, not as YAML, so one that only speaks of risk rules in another value is
refused too, and rules or a version in the form inside a quoted text are taken as they stand; "absent" sends a project
without rules of its own to the fixed path of gov-AIEOS, so a project should state its rules.
"""

import re

from aieos_bootstrap import base_files, writer

POLICY_FILE = writer.STATE_DIR + '/project.yaml'
KEYS = ('result', 'blob', 'text', 'findings')
_MISSING = ([writer.STATE_DIR + ' is missing'], [POLICY_FILE + ' is missing'])  # base_files' own words
_CONTROL = re.compile('[\\x00-\\x09\\x0b-\\x1f\\x7f-\\x9f\\ufeff\\u2028\\u2029]')
_NOT_LETTERS = re.compile('[^a-z]')
_LETTERS = ('riskrules', 'policyversion')
_ESCAPE = re.compile('\\\\[xuU][0-9a-fA-F]')
_WHOLE = re.compile('\\\\(?:x([0-9a-fA-F]{2})|u([0-9a-fA-F]{4})|U000([0-9a-fA-F]{5}))')  # one up to U+FFFFF
_CLOSED = re.compile('["\'] *[,:\\]}]')  # the end of a quoted text, with more behind it
_VERSION = re.compile('policy_version: v[1-9][0-9]*')
_RULES = 'risk_rules:'
_NAME = '(?:\\*\\*(?=[/"])|(?!\\.\\.?[/"])(?:\\*(?!\\*)|[A-Za-z0-9._-])+)'  # one name of a pattern
_PATTERN = '"' + _NAME + '(?:/' + _NAME + ')*"'
_MATCH = re.compile('  - match: \\{ paths: \\[' + _PATTERN + '(?:, ' + _PATTERN + ')*\\] \\}')
_RISK = re.compile('    risk: (?:low|medium|high|critical)')
_KEY = re.compile('[A-Za-z_]')
_ASTRAY = re.compile('match["\' ]*:', re.IGNORECASE)
_HEAD = '## 3. The rules\n\n```yaml\n%s\n' + _RULES + '\n'
_TAIL = '\n```\n'


def _answer(result, text=None, findings=(), blob=None):
    return {'result': result, 'blob': blob, 'text': text, 'findings': list(findings)}


def _refused(why):
    return _answer('refused', findings=['%s: %s' % (POLICY_FILE, why)])


def _comment(raw):
    return raw.lstrip(' ').startswith('#')


def _named(lines):
    """How often each key is named in these lines, read as one run of letters (r2)."""
    run = _NOT_LETTERS.sub('', ''.join(lines).lower())
    return [run.count(letters) for letters in _LETTERS]


def _read(raw):
    """A line with each whole escape up to U+FFFFF as the character it stands for (r3)."""
    return _WHOLE.sub(lambda m: chr(int(m.group(1) or m.group(2) or m.group(3), 16)), raw)


def _rules(text):
    control = _CONTROL.search(text) is not None
    lines = [raw for raw in text.replace('\0', '').split('\n')
             if raw.strip(' ') and (control or not _comment(raw) or _CLOSED.search(raw) is not None)]
    if not any(_named([_read(raw) for raw in lines])):
        return _answer('absent')
    if control:
        return _refused('a control character or a byte-order mark')
    if any(_ESCAPE.search(raw) for raw in lines):
        return _refused('a character is written as an escape (backslash and x, u or U), which could hide a key')
    if _RULES not in lines:
        return _refused('no line "risk_rules:" as the form asks for it')
    versions = [raw for raw in lines if _VERSION.fullmatch(raw)]
    if not versions:
        return _refused('no line "policy_version: v<number>" as the form asks for it')
    start = lines.index(_RULES) + 1
    end = next((k for k in range(start, len(lines)) if not lines[k].startswith((' ', '#'))), len(lines))
    block = [raw for raw in lines[start:end] if not _comment(raw)]
    if _named(lines[:start] + [raw for raw in lines[start:end] if _comment(raw)] + lines[end:]) != [1, 1]:
        return _refused('risk_rules or policy_version is named in a second place')
    if end < len(lines) and _KEY.match(lines[end]) is None:
        return _refused('the line after the rules does not begin with a letter, so a rule may be left out')
    others = [raw for raw in lines[:start] + lines[end:] if not _comment(raw)]
    if any(_ASTRAY.search(raw) for raw in others):
        return _refused('a line outside the rules holds "match:", so a rule may be left out')
    if ''.join(others[others.index(versions[0]) + 1:][:1]).startswith(' '):
        return _refused('the line after policy_version begins with a space, so the version may go on there')
    if not block:
        return _refused('risk_rules holds no rule')
    for k, raw in enumerate(block):
        if (_RISK if k % 2 else _MATCH).fullmatch(raw) is None:
            return _refused('line %d of risk_rules is out of form (rules by paths only, a match line and a risk line '
                            'each; a path of letters, digits, . _ - and *, with no / at its start or end)' % (k + 1))
    if len(block) % 2:
        return _refused('the last rule of risk_rules has no risk line')
    return _answer('present', _HEAD % versions[0] + '\n'.join(block) + _TAIL)


def rules_text(text):
    """The rules' text of a policy file's text, or why there is none; see the module docstring."""
    try:
        return _rules(text)
    except Exception as exc:
        return _refused('reading the text raised %s' % type(exc).__name__)


def read(repo, commit, run=None):
    """A project's own rules at a commit; see the module docstring."""
    got, found = base_files.read_file(repo, commit, POLICY_FILE, run)
    if found is not None:
        if found in _MISSING:
            return _answer('absent')
        return _answer('refused', findings=['policy: %s' % f for f in found])
    out = rules_text(got['text'])
    return dict(out, blob=got['blob']) if out['result'] == 'present' else out
