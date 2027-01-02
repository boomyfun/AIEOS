"""A project's own risk rules, read from its policy file, project.yaml in the project-state directory (task TASK-383;
DEF-0271; specification 2 section 7: the keys policy_version and risk_rules; specification 7 section 3: for a product
project the rules are those of its own project.yaml). It reads and refuses; it classes nothing and writes nothing.

``read(repo, commit, run=None)`` reads the policy file at the commit through base_files.read_file (Git's object store,
never the working tree) and gives a mapping with exactly result, blob, text, findings and parts:
- "present": the file holds its own rules in the one form below; blob is the file's blob id and text the rules' text;
- "absent": there is no project-state directory, no policy file in it, or a policy file that project_parts takes
  and that names none of the two keys and has no line on parts;
- "refused": the file was not read, or project_parts refuses it (below), or it names one of the two keys and is not in
  the form, or it is below the floor, or one of its patterns is the path of a folder at the commit; findings say why,
  and for a failed read whether the commit or the file was not read.
``rules_text(text)`` does the same for a text, without blob and without the look at folders. ``unmet(repo, commit, text,
run=None, parts=())`` gives, for a "present" text, one line for each pattern that meets no file at the commit (task
TASK-384); ``neither(found)`` gives the message for a project that has rules in neither place. None of them raises an
Exception. The lines at the left edge of the file and the parts that the project declares are read first, by
project_parts (task TASK-398; specification 2 section 7.3), so a file is "refused" too where such a line holds no key
that AIEOS knows, or holds one twice. A file that states rules has to say which parts the project has, or with the line
``parts: []`` that it names none; without that line it is "refused", and so are parts out of form and a line on parts
in a file without rules. parts is the list of the parts, empty unless the answer is "present". For each part that is
marked with auth, payments or crypto a rule, class high, stands in the text behind the project's own rules and before
the floor's, so a mark can raise a class and lower none. ``parts_told(repo, commit, parts, run=None)`` gives the lines
on them for the person at a start; launcher tells them only where the answer here is "present".
Four more functions (task TASK-385) are shared by the readers of a project's own files: ``not_one_file(paths)`` for the
write paths of a contract, and ``names_a_folder``, ``is_missing`` and ``unmet_patterns``; and three (task TASK-388):
``every_file``, the paths under a folder, its links and submodules among them, ``not_a_file``, what stands at a
write path, and ``covering``, the rules as the start check gets them.

The floor (task TASK-384; specification 2 section 10b) is scope_reconcile's, so it holds for the rules of either
place: a rule that gives low to a pattern that is not for texts is refused here with the number of the rule, and every
reader gets the floor's own critical rule behind the rules stated when none of them is refused.

What a caller does with "absent" is the caller's: resume_log_inputs and launcher.run_task then read the fixed file of
gov-AIEOS (scope_reconcile.POLICY_PATH), as before task TASK-383: the self-build's policy file names neither key; so
does evaluation_sources with the three fixed files of an evaluation (task TASK-402);
launcher.start, which reads the rules here only to tell its lines on the parts, on their folders and on the patterns
that meet no file, then tells none of them. A project that has neither file gets no inputs from the first and no class
from the second, with the message of neither(found).
"Refused" is never read as "absent": a file that means to state rules and fails the form does not send a caller to
another file.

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

Limits: a pattern that meets no file is told by aieos run, when it is given a write path (without one it reads no
rules), and at the start of a session, and refuses nothing; where the files were not listed (a name that is not UTF-8,
or more than base_files.MAX_ENTRIES files, among others), one line says so; only a pattern without "*" that is the path
of a folder from the root is refused, so "lib" for a folder app/lib is only told, and nothing is refused where the look
for that folder failed; a pattern that is the path of a submodule is neither refused nor told, since the list of files
names the submodule by its own path and no file in it, but it is told where Git is set to ignore that submodule, which
is then not in the list (_files); letters are compared as they are written; for the
start check "docs/**" covers what is below a folder docs and no file of that name (covering; task TASK-388), while the
lines told here, aieos run, the evaluation and scope drift read it as covering such a file too; no reader takes a list
of non-task paths from a project's policy file; scope drift and its review still read the fixed file only (DEF-0271),
while the evaluation reads the rules here since task TASK-402 (evaluation_sources);
a policy file under another name or in another case of its name is a missing one; a file is judged by
its lines and letters, not as YAML, so one that only speaks of risk rules in another value is refused too, and rules
or a version in the form inside a quoted text are taken as they stand; "absent" sends a project without rules of its own
to the fixed path of gov-AIEOS, so a project should state its rules.
"""

import hashlib
import re

from aieos_bootstrap import base_files, gitread, project_parts, resume_check, scope_reconcile, writer

POLICY_FILE = writer.STATE_DIR + '/project.yaml'
KEYS = ('result', 'blob', 'text', 'findings', 'parts')
_MISSING = ([writer.STATE_DIR + ' is missing'], [POLICY_FILE + ' is missing'])  # base_files' own words
_CONTROL = re.compile('[\\x00-\\x09\\x0b-\\x1f\\x7f-\\x9f\\ufeff\\u2028\\u2029]')
_NOT_LETTERS = re.compile('[^a-z]')
_LETTERS = ('riskrules', 'policyversion')
_ESCAPE = re.compile('\\\\[xuU][0-9a-fA-F]')
_WHOLE = re.compile('\\\\(?:x([0-9a-fA-F]{2})|u([0-9a-fA-F]{4})|U000([0-9a-fA-F]{5}))')  # one up to U+FFFFF
_CLOSED = re.compile('["\'] *[,:\\]}]')  # the end of a quoted text, with more behind it
_VERSION = re.compile('policy_version: v[1-9][0-9]*')
_RULES = 'risk_rules:'
_PATTERN = project_parts.PATTERN
_MATCH = re.compile('  - match: \\{ paths: \\[' + _PATTERN + '(?:, ' + _PATTERN + ')*\\] \\}')
_RISK = re.compile('    risk: (?:low|medium|high|critical)')
_KEY = re.compile('[A-Za-z_]')
_ASTRAY = re.compile('match["\' ]*:', re.IGNORECASE)
_HEAD = '## 3. The rules\n\n```yaml\n%s\n' + _RULES + '\n'
_TAIL = '\n```\n'
MAX_LINES = 20


def _answer(result, text=None, findings=(), blob=None, parts=()):
    return {'result': result, 'blob': blob, 'text': text, 'findings': list(findings), 'parts': list(parts)}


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
    declared = project_parts.parts_of(text)
    if declared['result'] == 'refused':
        return _refused(declared['findings'][0])
    control = _CONTROL.search(text) is not None
    lines = [raw for raw in text.replace('\0', '').split('\n')
             if raw.strip(' ') and (control or not _comment(raw) or _CLOSED.search(raw) is not None)]
    if not any(_named([_read(raw) for raw in lines])):
        return _answer('absent') if declared['result'] == 'absent' else _refused(
            'it has a line on parts and states no risk rules; write the rules there too, or take that line out')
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
    text = _HEAD % versions[0] + '\n'.join(block + project_parts.high_rules(declared['parts'])) + _TAIL
    low = scope_reconcile.floor_findings(text)
    if low:
        return _refused(low[0])
    if declared['result'] == 'absent':
        return _refused('it states risk rules and does not say which parts the project has; write at the start of a '
                        'line "parts: []", which says that it names none, or "parts:" with the parts below it')
    return _answer('present', text, parts=declared['parts'])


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
        what = POLICY_FILE if _is_commit(repo, commit, run) else 'the commit %s' % (commit,)
        return _answer('refused', findings=['policy: %s was not read: %s' % (what, f) for f in found])
    out = rules_text(got['text'])
    if out['result'] != 'present':
        return out
    for who, pattern in _patterns(out['text'], out['parts']):
        if names_a_folder(repo, commit, pattern, run):
            return _refused('%s names the folder "%s" alone, which does not stand for the files below it; '
                            'write "%s/**"' % (who, pattern, pattern))
    return dict(out, blob=got['blob'])


def names_a_folder(repo, commit, pattern, run=None):
    """Whether a pattern without "*" is the path of a folder at the commit; False too where that look failed."""
    return '*' not in pattern and base_files.read_file(repo, commit, pattern, run)[1] == [
        '%s is a tree, not a blob' % pattern]  # base_files' own words


def is_missing(found, path):
    """Whether found, the findings of base_files on a path, say that it or a folder above it is missing."""
    names = path.split('/')
    return found in [['/'.join(names[:k + 1]) + ' is missing'] for k in range(len(names))]


def not_one_file(paths):
    """One finding for each write path of a contract that is not written as the path of one file: it holds a "*" or a
    backslash, or one of its names is empty or ends with "." or a space, as "." and ".." do (task TASK-385). Such an
    entry can stand for a file that no rule names, or hide the folder it is in, while the start check gives it the class
    of the rules it meets by its text. resume_log_inputs asks this for a project with rules of its own. It reads the
    writing alone, so it does not see a ":" or a short name such as "A~1.MD", which Windows can take for another file, a
    control character, or a path that is a folder, a link or a submodule at the commit."""
    return ['contract: the write path %r is not the path of one file, so its risk class is not certain; name each file '
            'by its path from the root, such as "app/main.py"' % (path,) for path in paths
            if '*' in path or '\\' in path or any(n == '' or n.endswith(('.', ' ')) for n in path.split('/'))]


def not_a_file(repo, commit, paths, run=None):
    """One finding for each write path that at the commit is no file and no free place for one (task TASK-388): a
    folder, a symbolic link, a submodule, a place below a file, a link or a submodule, or a name that base_files does
    not look up (a space, a quote, a backslash, a sign outside ASCII). A path that is missing is free; a file that is
    no UTF-8 text or is too long to read is a file. A look that failed is a finding too. Not closed
    (DEF-0254): letters are compared as they are written, so another spelling of a link or a submodule, which Windows
    takes for the same, counts as missing here, and a file written there can land behind the link or in the
    submodule."""
    out = []
    for path in paths:
        found = base_files.read_file(repo, commit, path, run)[1]
        if found is None or is_missing(found, path) or found == ['%s does not decode as UTF-8' % path] or (
                len(found) == 1 and found[0].startswith('the blob %s is over ' % path)):  # base_files' own words
            continue
        out.append('contract: the write path %r is not the path of a file that a session can write: %s'
                   % (path, '; '.join(found)))
    return out


def covering(rules, paths):
    """(rules, findings) for the start check (task TASK-388; DEF-0254). The check reads a path without "/" as that name
    in any folder, so by the patterns themselves a file at the root meets each rule on a whole folder tree. So each
    rule gets, in the place of its patterns, the write paths that it covers as _covers reads them, and a rule that
    covers none is left out. One finding for each write path that no rule covers. Left on the strict side: when one
    contract writes a file at the root and one of the same name in a folder, each also gets the class of the other.
    After the start (task TASK-401) the judge of a session's writes, the capture of its change and scope_drift read a
    write path with neither "/" nor "*" as the one file at the root too (scope_drift.holds). Not closed (DEF-0254):
    evaluation's walk and deferred_touch still take it as that name in any folder, by which the one refuses more and
    the other shows more, and so does the scope step of the CI workflow."""
    out = []
    for rule in rules:
        mine = [path for path in paths if any(_covers(pattern, path) for pattern in rule['match']['paths'])]
        if mine:
            out.append(dict(rule, match={'paths': mine}))
    bare = [path for path in paths if not any(path in rule['match']['paths'] for rule in out)]
    return out, ['contract: no rule of %s covers the write path %r, so it has no risk class; write a rule there that '
                 'names it or the folder it is in, its letters as they are written' % (POLICY_FILE, path)
                 for path in bare]


def _is_commit(repo, commit, run):
    """Whether Git answers that the commit is one, asked after a read of the policy file failed."""
    try:
        got = (gitread.run if run is None else run)(repo, ['cat-file', '-t', commit], base_files.TIMEOUT)
        return got['error'] is None and got['exit'] == 0 and got['out'] == b'commit\n'
    except Exception:
        return False


def _patterns(text, parts=()):
    """(who names it, the pattern) for each pattern of a text that read gave as "present" and of its parts. Left out
    are the floor's own rule, the last one, and before it those of the marked parts, which are named by their parts."""
    rules = scope_reconcile.rules_from_policy(text)[:-1]
    own = rules[:len(rules) - sum(1 for part in parts if part['tags'])]
    return [('rule %d' % n, pattern) for n, rule in enumerate(own, 1) for pattern in rule['match']] + [
        ('the part ' + part['id'], pattern) for part in parts for pattern in part['paths']]


def _files(repo, commit, run):
    """The paths of the commit's files, by one call of Git against the empty tree, or None if they were not listed.
    Unlike base_files.list_paths it takes a name with a space, a symbolic link and a submodule, but not a submodule
    that Git's configuration or .gitmodules says to ignore; a name that is not UTF-8 gives None."""
    try:
        make = hashlib.sha1 if len(commit) == 40 else hashlib.sha256
        empty = make(b'tree 0\0', usedforsecurity=False).hexdigest()
        ask = gitread.run if run is None else run
        got = ask(repo, gitread.DIFF_PARENT + [empty, commit], base_files.TIMEOUT)
        parsed = gitread.parse_paths(got['out'])
        done = got['error'] is None and got['exit'] == 0 and parsed['error'] is None
        return parsed['paths'] if done and len(parsed['paths']) <= base_files.MAX_ENTRIES else None
    except Exception:
        return None


def every_file(repo, commit, prefix, run=None):
    """((paths, odd), None), or (None, findings): the sorted paths below a folder ("" for the root) by the walk of
    base_files.list_paths, with its steps (base_files' private _start, _root, _walk_trees, _listing and _kind_check)
    and its bounds, but for two points (task TASK-388): every name that is UTF-8 is taken, in the folder's own path
    too, so one with a space, a quote, a backslash, a control character or a sign outside ASCII; and a symbolic link
    and a submodule below the folder are each one path, and stand in odd with their ids. A name that is not UTF-8 is
    refused. No setting of Git on submodules takes part."""
    paths, odd, places = [], {}, 0
    try:
        if type(prefix) is not str or len(prefix) > base_files.MAX_PATH or any(
                '\ud800' <= ch <= '\udfff' for ch in prefix):
            raise base_files._Stop(['argument: prefix is not a str of UTF-8 of at most MAX_PATH characters'])
        names = prefix.split('/') if prefix else []
        if any(name in ('', '.', '..') for name in names):
            raise base_files._Stop(['argument: prefix has a name out of form: %r' % prefix])
        state = base_files._start(repo, commit, run)
        stack = [(base_files._walk_trees(state, base_files._root(state, commit), names), names)]
        while stack:
            tree, at = stack.pop()
            places += 1
            for name, (mode, kind, oid) in base_files._listing(state, tree).items():
                here = '/'.join(at + [name])
                if any('\ud800' <= ch <= '\udfff' for ch in name):
                    raise base_files._Stop(['%r is a name that is not UTF-8' % here])
                if kind == 'commit' or mode == base_files._LINK_MODE:
                    odd[here] = oid
                else:
                    base_files._kind_check(here, mode, kind)
                if kind == 'tree':
                    stack.append((oid, at + [name]))
                else:
                    paths.append(here)
            for count, what, bound in ((places, 'folders', base_files.MAX_PLACES),
                                       (len(paths), 'files', base_files.MAX_ENTRIES),
                                       (len(at) + 1, 'names in a path', base_files.MAX_DEPTH)):
                if count > bound:
                    raise base_files._Stop(['more than %d %s below %r' % (bound, what, prefix)])
        return (sorted(paths), odd), None
    except base_files._Stop as stop:
        return None, stop.findings
    except Exception as exc:
        return None, ['every_file: an unexpected %s' % type(exc).__name__]


def _meets(pattern, path):
    """Whether a file's path matches a pattern, as governor.matches reads them, but by the matching of the start check,
    whose steps are bounded by the lengths of the two, so that many names or stars in a pattern do not raise. The time
    of a start grows with the patterns, their names and the files. Both get a "/" in front, since meet reads a path
    without one as that name in any folder. A "*" in a file's own name stands for any text there."""
    return resume_check.meet('/' + (pattern if '/' in pattern else '**/' + pattern), '/' + path)


def _covers(pattern, path):
    """_meets, but that "**" at the end stands for one name at least, so that "docs/**" does not cover a file that is
    itself named docs (task TASK-388)."""
    return _meets(pattern + '/*' if pattern.endswith('/**') else pattern, path)


def unmet(repo, commit, text, run=None, parts=()):
    """One line for each pattern of a "present" text, and of its parts when they are given, that meets no file at the
    commit, at most MAX_LINES and then one with the number of the others; or one line alone, that this was not looked
    at; see the module docstring. A caller that leaves the parts out gets a marked part's rule by its number."""
    return unmet_patterns(repo, commit, lambda: _patterns(text, parts), ('policy', 'rules', POLICY_FILE), run)


def parts_told(repo, commit, parts, run=None):
    """The lines on the parts for the person at a start (task TASK-398): project_parts.told, and one for each part
    whose folder is no folder at the commit, or for which that look failed; at most MAX_LINES of these and then one
    with the number of the others. Nothing is refused for it: a part may be declared before its folder is made."""
    out = []
    for part in parts:
        if part['folder'] != '.' and not names_a_folder(repo, commit, part['folder'], run):
            out.append('policy: the folder "%s" of the part %s was not found as a folder at the commit, its letters '
                       'compared as they are written, or the look for it failed' % (part['folder'], part['id']))
    more = len(out) - MAX_LINES
    return project_parts.told(parts) + out[:MAX_LINES] + (
        ['policy: %d more parts name a folder that was not found' % more] if more > 0 else [])


def unmet_patterns(repo, commit, pairs, words, run=None):
    """unmet's lines for the pairs (who names it, pattern) that pairs() gives; words are the first word of each line,
    what the file holds and the file (task TASK-385: project_constitution asks for its scopes)."""
    first, what, name = words
    paths = _files(repo, commit, run)
    if paths is None:
        return ['%s: the files at the commit were not listed, so whether each path in the %s of %s meets a '
                'file was not looked at' % words]
    try:
        out = ['%s: %s of %s names "%s", which meets no file at the commit, its letters compared as they '
               'are written; look whether a name in it is misspelt' % (first, who, name, pattern)
               for who, pattern in pairs() if not any(_meets(pattern, path) for path in paths)]
    except Exception as exc:
        return ['%s: whether each path in the %s of %s meets a file was not looked at: matching them raised %s'
                % (words + (type(exc).__name__,))]
    more = len(out) - MAX_LINES
    return out[:MAX_LINES] + (['%s: %d more paths in the %s meet no file' % (first, more, what)] if more > 0 else [])


def neither(found):
    """For a project whose rules are "absent": the message for the person when found, the findings of base_files on
    the fixed file, say that it is missing too, else None."""
    if not is_missing(found, scope_reconcile.POLICY_PATH):
        return None
    return ('%s states no risk rules; write there the line "policy_version: v1", the line "risk_rules:" and two '
            'lines for each rule, such as \'  - match: { paths: ["docs/**", "*.md"] }\' and "    risk: low" for the '
            'texts, and the same with "medium" or more for each folder of the program, and the line "parts: []", or '
            '"parts:" with the parts of the project below it' % POLICY_FILE)
