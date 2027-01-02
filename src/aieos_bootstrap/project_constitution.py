"""A project's own constitution, read from constitution.yaml in the project-state directory (task TASK-385; DEF-0271;
specification 2 sections 4.1 and 10b). It reads and refuses; it checks no article and writes nothing.

``read(repo, commit, run=None)`` reads the file at the commit through base_files.read_file (Git's object store, never
the working tree) and gives a mapping with exactly result, blob, articles, blocks and findings:
- "present": the file has the one form below; articles are the Resume Check's, {id, scope, applicability, violated} with
  scope {paths: [...]} or null, applicability {task_types: [...]} or null and violated null; blocks the lines of each
  article by its id, each as it is written, without comment lines and lines of blanks, for a session's Work Order;
- "absent": there is no project-state directory or no such file in it;
- "refused": the file was not read, or is not in the form, or a pattern of a scope is the path of a folder at the
  commit; findings say why. "Refused" is never read as "absent", so such a file sends no caller to another one.
``parse(text)`` does the same for a text, without blob and without the look at folders. ``told(repo, commit, run=None)``
gives the lines for a person at the start of a session. ``neither(found)`` gives the message for a project that has a
constitution in neither place. ``evidence_of(own)`` gives, for a "present" answer, {id: its evidence_required} of the
articles that have one (task TASK-402); for another answer it can raise. None of the others raises an Exception.

What a caller does with "absent" is the caller's: resume_log_inputs and base_inputs then read the fixed file of
gov-AIEOS (scope_reconcile.CONSTITUTION_PATH), since that repository has no constitution.yaml and its past decisions
are replayed, and reconcile_values the articles of its evaluation policy.

The form, by lines and not as YAML; a line of blanks and a line whose first character after its blanks is # are skipped:
(c1) no control character but the line feed, no U+FEFF, U+2028 or U+2029;
(c2) the first line is ``version: v<number>``, the number with no leading 0; the second is ``constitution: []``, and
then nothing follows, or ``constitution:``, and then one article at least and nothing else;
(c3) an article is, in this order, ``  - id: <letters A to Z>-<digits>`` and with four spaces before them ``category``
(architecture, correctness, security or operational), ``rule`` (a text in double quotes, in any language, with no double
quote and no backslash in it, not of blanks alone), ``check`` (deterministic, partial or judgment),
``evidence_required`` (``[<type>, ...]``) for partial and judgment and for no other, ``severity`` (blocking, warning or
advisory), and where wanted ``scope: { paths: ["<pattern>", ...] }``, a pattern in project_rules' form, and
``applicability: { task_types: [<type>, ...] }``. No id is there twice.
So tool, enforcement and scope.components are refused as any other key is: nothing reads them for another project.

Limits: no check of an article runs in another project, so a start lists every article that applies as uncovered and is
not stopped by it, while the evaluation of a task asks for its evidence; an article without a scope is for the whole
project and reaches a session only when its contract lists it
(specification 3 section 2, check 6), which told says; the types of evidence and of tasks are words that no list bounds
here, so a misspelt task type makes an article apply to no task and is not told; a scope that meets no file is told and
refuses nothing, with the limits that project_rules.unmet states; where the look for a folder named alone failed, the
scope is taken; a file under another name or in another case of its name is a missing one; the scope's drift and review
do not read this file (DEF-0271, task 6 of piece B); reconcile_values does, for the look at each start, and so does
evaluation_sources, for what the evaluation of a task asks for (task TASK-402): both take an article without a scope for
every path, also one that no contract lists.
"""

import re

from aieos_bootstrap import base_files, project_rules, scope_reconcile, writer

CONSTITUTION_FILE = writer.STATE_DIR + '/constitution.yaml'
KEYS = ('result', 'blob', 'articles', 'blocks', 'findings')
_MISSING = ([writer.STATE_DIR + ' is missing'], [CONSTITUTION_FILE + ' is missing'])  # base_files' own words
_VERSION = re.compile('version: v[1-9][0-9]*')
_WORDS = '\\[([a-z][a-z0-9_-]*(?:, [a-z][a-z0-9_-]*)*)\\]'
_ID = re.compile('  - id: ([A-Z]+-[0-9]+)')
_FIELDS = (  # name, its line, whether an article must have it (None: as its check asks)
    ('category', re.compile('    category: (architecture|correctness|security|operational)'), True),
    ('rule', re.compile('    rule: "( *[^ "\\\\][^"\\\\]*)"'), True),
    ('check', re.compile('    check: (deterministic|partial|judgment)'), True),
    ('evidence_required', re.compile('    evidence_required: ' + _WORDS), None),
    ('severity', re.compile('    severity: (blocking|warning|advisory)'), True),
    ('scope', re.compile('    scope: \\{ paths: \\[(' + project_rules._PATTERN + '(?:, ' + project_rules._PATTERN
                         + ')*)\\] \\}'), False),
    ('applicability', re.compile('    applicability: \\{ task_types: ' + _WORDS + ' \\}'), False))


def _answer(result, articles=None, blocks=None, findings=(), blob=None):
    return {'result': result, 'blob': blob, 'articles': articles, 'blocks': blocks, 'findings': list(findings)}


def _refused(why):
    return _answer('refused', findings=['%s: %s' % (CONSTITUTION_FILE, why)])


def _parse(text):
    if project_rules._CONTROL.search(text) is not None:
        return _refused('a control character or a byte-order mark')
    lines = [raw for raw in text.split('\n') if raw.strip(' ') and not raw.lstrip(' ').startswith('#')]
    if not lines or _VERSION.fullmatch(lines[0]) is None:
        return _refused('its first line is not "version: v<number>"')
    if lines[1:] == ['constitution: []']:
        return _answer('present', [], {})
    if lines[1:2] != ['constitution:'] or len(lines) == 2:
        return _refused('after the version stands "constitution: []" alone, or "constitution:" and an article or more')
    articles, blocks, k = [], {}, 2
    while k < len(lines):
        start, head = k, _ID.fullmatch(lines[k])
        if head is None:
            return _refused('"%s" is not the first line of an article, "  - id: <LETTERS>-<number>"' % lines[k][:80])
        name, k, got = head.group(1), k + 1, {}
        if name in blocks:
            return _refused('the id %s is there twice' % name)
        for field, form, must in _FIELDS:
            found = form.fullmatch(lines[k]) if k < len(lines) else None
            must = got['check'] != 'deterministic' if must is None else must
            if found is not None and field == 'evidence_required' and not must:
                return _refused('article %s: evidence_required is for the checks partial and judgment' % name)
            if found is None and must:
                return _refused('article %s: its %s is missing, out of its place or out of form; in its place stands '
                                '"%s"' % (name, field, ''.join(lines[k:k + 1])[:80]))
            if found is not None:
                got[field], k = found.group(1), k + 1
        line = ''.join(lines[k:k + 1])
        if line.startswith(' ') and not line.lstrip(' ').startswith('- '):
            return _refused('article %s: its field %s is out of its place, out of form or no field of an article: "%s"'
                            % (name, line.strip(' ').partition(':')[0][:40], line[:80]))
        blocks[name] = '\n'.join(lines[start:k])
        articles.append({
            'id': name, 'violated': None,
            'scope': {'paths': got['scope'][1:-1].split('", "')} if 'scope' in got else None,
            'applicability': {'task_types': got['applicability'].split(', ')} if 'applicability' in got else None})
    return _answer('present', articles, blocks)


def parse(text):
    """The articles of a constitution's text, or why there are none; see the module docstring."""
    try:
        return _parse(text)
    except Exception as exc:
        return _refused('reading the text raised %s' % type(exc).__name__)


def _patterns(articles):
    """(the id of its article, the pattern) for each pattern of a scope."""
    return [(a['id'], pattern) for a in articles if a['scope'] is not None for pattern in a['scope']['paths']]


def read(repo, commit, run=None):
    """A project's own constitution at a commit; see the module docstring."""
    got, found = base_files.read_file(repo, commit, CONSTITUTION_FILE, run)
    if found is not None:
        return _answer('absent') if found in _MISSING else _answer(
            'refused', findings=['constitution: %s was not read: %s' % (CONSTITUTION_FILE, f) for f in found])
    out = parse(got['text'])
    if out['result'] != 'present':
        return out
    for name, pattern in _patterns(out['articles']):
        if project_rules.names_a_folder(repo, commit, pattern, run):
            return _refused('article %s: its scope names the folder "%s" alone, which does not stand for the files '
                            'below it; write "%s/**"' % (name, pattern, pattern))
    return dict(out, blob=got['blob'])


def told(repo, commit, run=None):
    """For a "present" constitution the lines for a person at a session's start: each scope that meets no file at the
    commit, or one line that the files at the commit were not listed or that matching them raised, and each article
    without a scope; for any other answer none."""
    own = read(repo, commit, run)
    if own['result'] != 'present':
        return []
    out = [('constitution: article %s of %s has no scope, so a session is given it only when its contract lists it'
            % (a['id'], CONSTITUTION_FILE)) for a in own['articles'] if a['scope'] is None]
    pairs = [('article ' + name, pattern) for name, pattern in _patterns(own['articles'])]
    return out + (project_rules.unmet_patterns(repo, commit, lambda: pairs,
                                               ('constitution', 'articles', CONSTITUTION_FILE), run) if pairs else [])


def evidence_of(own):
    """{id: [type, ...]} of the articles of a "present" answer that have an evidence_required, by their lines."""
    form = next(form for name, form, _ in _FIELDS if name == 'evidence_required')
    found = {a['id']: [form.fullmatch(line) for line in own['blocks'][a['id']].split('\n')] for a in own['articles']}
    return {name: m.group(1).split(', ') for name, lines in found.items() for m in lines if m is not None}


def neither(found):
    """For a project whose constitution is "absent": the message for the person when found, the findings of base_files
    on the fixed file, say that it is missing too, else None."""
    if not project_rules.is_missing(found, scope_reconcile.CONSTITUTION_PATH):
        return None
    return ('%s is missing; a project without articles needs two lines there, "version: v1" and "constitution: []"'
            % CONSTITUTION_FILE)
