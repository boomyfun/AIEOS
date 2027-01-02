"""Unit tests of aieos_bootstrap.claude_code (task TASK-061, rules R1 to R8): the hooks mapping's arguments, concerns,
Windows paths, write-set, git push, allowlist, refusal records and results, over hook-input mappings made up for the
test. No process starts and no file is written. Each test names its criteria in its own docstring."""

import ast
import pathlib
import unittest

from aieos_bootstrap import claude_code
from aieos_bootstrap import records

SRC = pathlib.Path(__file__).resolve().parents[2] / 'src' / 'aieos_bootstrap' / 'claude_code.py'
ROOT = 'C:\\proj\\repo'
TASK = 'TASK-100'
WS = ['docs/notes/**', 'src/app/*.py']
ALLOW = ['git status', 'python tests/run_tests.py', 'bash', 'sh', 'powershell']
RID = 'obs-1'
REC = 'a test session'


def call(tool, inp, cwd=None, root=ROOT, task=TASK, ws=None, allow=None, rid=RID, rec=REC):
    hook = {'tool_name': tool, 'tool_input': inp}
    if cwd is not None:
        hook['cwd'] = cwd
    return claude_code.judge(hook, root, task, WS if ws is None else ws, ALLOW if allow is None else allow, rid, rec)


def write(path, cwd=None, **kw):
    return call('Write', {'file_path': path, 'content': 'x'}, cwd=cwd, **kw)


def bash(cmd, **kw):
    return call('Bash', {'command': cmd}, **kw)


class Arguments(unittest.TestCase):
    def test_wrong_arguments_refused_without_record(self):
        """TASK-061 AC1: each wrong argument gives refuse, reason argument, a finding and no record."""
        cases = [dict(root='relative\\root'), dict(root=''), dict(task='TASK-x'), dict(ws=[]), dict(ws=['a//b']),
                 dict(ws=['a b']), dict(ws='docs/**'), dict(allow=['']), dict(allow=['a\nb']), dict(allow='git'),
                 dict(rid=''), dict(rec='')]
        for kw in cases:
            r = write('C:\\proj\\repo\\docs\\notes\\a.md', **kw)
            self.assertEqual((r['verdict'], r['reason'], r['record']), ('refuse', 'argument', None), kw)
            self.assertTrue(r['findings'], kw)
        r = claude_code.judge('not a mapping', ROOT, TASK, WS, ALLOW, RID, REC)
        self.assertEqual((r['verdict'], r['reason'], r['record']), ('refuse', 'argument', None))

    def test_right_arguments_pass(self):
        """TASK-061 AC1: well-formed arguments reach the concern."""
        r = write('C:\\proj\\repo\\docs\\notes\\a.md')
        self.assertEqual(r['verdict'], 'allow')


class Concerns(unittest.TestCase):
    def test_named_tools(self):
        """TASK-061 AC2: Write and Edit are write, Bash and PowerShell shell, Read, Grep and Glob read (allow, no
        record)."""
        self.assertEqual(call('Edit', {'file_path': 'C:/proj/repo/docs/notes/a.md', 'old_string': 'a', 'new_string': 'b'})['concern'], 'write')
        self.assertEqual(call('PowerShell', {'command': 'git status'})['concern'], 'shell')
        for tool in ('Read', 'Grep', 'Glob'):
            r = call(tool, {'file_path': 'C:/elsewhere/x'})
            self.assertEqual((r['verdict'], r['concern'], r['reason'], r['record']), ('allow', 'read', 'read', None))

    def test_other_tools_uncovered(self):
        """TASK-061 AC2: MultiEdit, NotebookEdit, an mcp__ name, Agent, WebFetch, a missing or non-string name and a
        non-mapping tool_input are uncovered, reason tool, never allow."""
        for tool in ('MultiEdit', 'NotebookEdit', 'mcp__Claude_Browser__navigate', 'Agent', 'WebFetch', None, 7):
            r = call(tool, {'file_path': 'C:/proj/repo/docs/notes/a.md'})
            self.assertEqual((r['verdict'], r['reason'], r['record']), ('uncovered', 'tool', None), tool)
        r = claude_code.judge({'tool_name': 'Write', 'tool_input': 'x'}, ROOT, TASK, WS, ALLOW, RID, REC)
        self.assertEqual((r['verdict'], r['reason']), ('uncovered', 'tool'))
        r = claude_code.judge({}, ROOT, TASK, WS, ALLOW, RID, REC)
        self.assertEqual(r['verdict'], 'uncovered')

    def test_missing_input_uncovered(self):
        """TASK-061 AC2: a write without a string path, a shell call without a string command, uncovered, input."""
        self.assertEqual((call('Write', {})['verdict'], call('Write', {})['reason']), ('uncovered', 'input'))
        self.assertEqual(call('Write', {'file_path': 3})['reason'], 'input')
        self.assertEqual((bash(None)['verdict'], bash(None)['reason']), ('uncovered', 'input'))
        self.assertEqual(call('Bash', {})['verdict'], 'uncovered')


class Paths(unittest.TestCase):
    def test_normal_forms(self):
        """TASK-061 AC3: separators, ".", "..", case of the root, and the normalised form."""
        n = claude_code.normalise_path
        self.assertEqual(n(ROOT, None, 'C:\\proj\\repo\\docs\\notes\\a.md'), ('ok', 'docs/notes/a.md'))
        self.assertEqual(n(ROOT, None, 'c:/PROJ/Repo/docs/./x/../notes/a.md'), ('ok', 'docs/notes/a.md'))
        self.assertEqual(n(ROOT, 'C:\\proj\\repo\\docs', 'notes\\a.md'), ('ok', 'docs/notes/a.md'))
        self.assertEqual(n(ROOT, None, 'C:/proj/repo/Docs/notes/a.md'), ('ok', 'Docs/notes/a.md'))

    def test_the_root_by_ascii_case_only(self):
        """TASK-061 AC3 (task TASK-337): only ASCII letters of the root may differ in case; U+212A is not "k", another
        case of a non-ASCII letter is outside, and no path here raises, one with a lone surrogate included."""
        n, root = claude_code.normalise_path, 'C:\\work\\p'
        self.assertEqual(n(root, None, 'c:/WORK/P/a.py'), ('ok', 'a.py'))
        self.assertEqual(n(root, None, 'C:\\wor\u212a\\p\\a.py')[0], 'outside')
        self.assertEqual(n('C:\\wor\u212a', None, 'C:\\work\\a.py')[0], 'outside')
        self.assertEqual(n('C:/x\u00e9/p', None, 'C:/x\u00e9/p/a.py'), ('ok', 'a.py'))
        self.assertEqual(n('C:/x\u00e9/p', None, 'C:/x\u00c9/p/a.py')[0], 'outside')
        self.assertEqual(n(root, None, 'C:/wor\ud800/p/a.py')[0], 'outside')
        self.assertEqual(n('C:/wor\ud800', None, 'C:/wor\ud800/a.py'), ('ok', 'a.py'))

    def test_a_look_alike_root_is_refused(self):
        """TASK-061 AC3 (task TASK-337): the judge refuses a write under a folder that only str.lower takes for the root,
        and allows one under the root in another ASCII case."""
        refused = write('C:\\wor\u212a\\p\\a.py', root='C:\\work\\p', ws=['a.py'])
        self.assertEqual((refused['verdict'], refused['concern']), ('refuse', 'write'))
        self.assertEqual(write('C:\\WORK\\p\\a.py', root='C:\\work\\p', ws=['a.py'])['verdict'], 'allow')

    def test_outside_and_uncovered(self):
        """TASK-061 AC3: outside root, a relative path with no cwd, and the uncovered forms."""
        n = claude_code.normalise_path
        self.assertEqual(n(ROOT, None, 'C:/proj/other/a.md')[0], 'outside')
        self.assertEqual(n(ROOT, None, 'C:/proj/repo/../other/a.md')[0], 'outside')
        self.assertEqual(n(ROOT, None, 'D:/proj/repo/a.md')[0], 'outside')
        self.assertEqual(n(ROOT, None, 'C:/proj/repo')[0], 'outside')
        self.assertEqual(n(ROOT, None, 'C:/proj/repo-x/a.md')[0], 'outside')
        self.assertEqual(n(ROOT, None, 'C:/../../a.md')[0], 'outside')
        for p in ('docs/a.md', 'C:/proj/repo/a.md:stream', '\\\\?\\C:\\proj\\repo\\a.md', '\\\\.\\C:\\a',
                  '\\\\server\\share\\a', '/proj/repo/a', 'C:/proj/repo/a.md.', 'C:/proj/repo/a.md ',
                  'C:/proj/repo/.../a', 'C:/proj/repo/   /a', 'C:/proj/repo/a\x00b', 'x:y', ''):
            self.assertEqual(n(ROOT, None, p)[0], 'uncovered', p)
        self.assertEqual(n('relative', None, 'C:/a')[0], 'uncovered')
        self.assertEqual(n(ROOT, 'rel', 'docs/a.md')[0], 'uncovered')


class WriteSet(unittest.TestCase):
    def test_inside_allowed(self):
        """TASK-061 AC4: a path matching a write-set pattern by governor.matches is allowed."""
        for p in ('C:/proj/repo/docs/notes/a.md', 'C:/proj/repo/docs/notes/x/y.md', 'C:/proj/repo/src/app/m.py'):
            r = write(p)
            self.assertEqual((r['verdict'], r['reason'], r['record']), ('allow', 'write_set', None), p)

    def test_outside_refused_with_record(self):
        """TASK-061 AC4, TASK-061 AC7: outside the write-set, outside root, and a case difference are refused with the record."""
        r = write('C:/proj/repo/src/app/sub/m.py')
        self.assertEqual((r['verdict'], r['reason']), ('refuse', 'write_set'))
        self.assertEqual(r['record']['refers_to'], 'src/app/sub/m.py')
        self.assertEqual(r['record']['evidence_type'], 'write_outside_write_set')
        r = write('C:/elsewhere/a.md')
        self.assertEqual((r['verdict'], r['record']['refers_to']), ('refuse', 'C:/elsewhere/a.md'))
        r = write('C:/proj/repo/Docs/notes/a.md')
        self.assertEqual(r['verdict'], 'refuse')
        r = write('C:/proj/repo/a.md:s')
        self.assertEqual((r['verdict'], r['reason'], r['record']), ('uncovered', 'path', None))


class BareEntry(unittest.TestCase):
    def test_a_name_without_a_folder_is_the_file_at_the_root(self):
        """TASK-061 AC4, amended by the contract of TASK-401 (its AC1): for the entry README.md an edit or a write of
        that file at the root is allowed, and one of the same name in a folder, or in other letters, is refused with its
        record; an entry with "*" or "/" is read as before."""
        for ws, path, want in ((['README.md'], 'README.md', 'allow'), (['README.md'], 'docs/README.md', 'refuse'),
                               (['README.md'], 'contracts/README.md', 'refuse'), (['README.md'], 'readme.md', 'refuse'),
                               (['README.md', 'docs/**'], 'docs/README.md', 'allow'),
                               (['*.md'], 'docs/README.md', 'allow'), (['**'], 'docs/README.md', 'allow'),
                               (['docs/README.md'], 'README.md', 'refuse')):
            for tool in ('Write', 'Edit'):
                r = call(tool, {'file_path': 'C:/proj/repo/' + path}, ws=ws)
                self.assertEqual((r['verdict'], r['reason']), (want, 'write_set'), (ws, path, tool))
                self.assertEqual(r['record'] and r['record']['refers_to'], None if want == 'allow' else path)


class Push(unittest.TestCase):
    CASES = ['git push', 'git -C d push', 'git -c a=b push', '/usr/bin/git push', 'git.exe push',
             'echo a && git push', '(git push)', '$(git push)', '`git push`', 'env X=1 git push',
             'bash -c "git push"', "sh -c 'git push'", 'powershell -Command "git push"',
             'git --git-dir=x push origin', 'C:\\Git\\bin\\git.exe push', 'X=1 git push']

    def test_pushes_refused(self):
        """TASK-061 AC5: every listed push form is refused, reason push, even with bash, sh and powershell allowed."""
        for c in self.CASES:
            r = bash(c, allow=ALLOW + ['git', 'echo', 'env', '/usr/bin/git', 'git.exe', 'X=1', 'C:\\Git\\bin\\git.exe'])
            self.assertEqual((r['verdict'], r['reason']), ('refuse', 'push'), c)
            self.assertEqual(r['record']['evidence_type'], 'git_push_refused', c)

    def test_push_in_any_case_refused(self):
        """TASK-061 AC5 (D-1228 F10): "push" in any letter case is refused, reason push, even with git allowed."""
        for c in ('git PUSH origin', 'git Push', 'git pUsH', 'git -C d PUSH'):
            r = bash(c, allow=['git'])
            self.assertEqual((r['verdict'], r['reason'], r['record']['evidence_type']),
                             ('refuse', 'push', 'git_push_refused'), c)
        self.assertEqual(bash('git status', allow=['git'])['verdict'], 'allow')

    def test_quoted_and_assigned_push(self):
        """TASK-061 AC5 (D-1212 F1): quotes or a backslash inside a nested shell, and "push" inside an option value,
        are refused, reason push, even with bash, sh and git allowed."""
        allow = ['bash', 'sh', 'git']
        for c in ('bash -c "git pu\'\'sh"', "sh -c 'git p\\ush'", 'git -c alias.x=push x', 'git config alias.x push',
                  'bash -c "g\\it push"', 'P=push && git $P'):
            r = bash(c, allow=allow + ['P=push'])
            self.assertEqual((r['verdict'], r['reason']), ('refuse', 'push'), c)

    def test_expansions_with_git(self):
        """TASK-061 AC5 (D-1212 F2): a git word with any "$", "`" or "%" is refused, reason push (unsure)."""
        for c in ('git $P', 'P=pu && git ${P}sh', 'git %CMD%', 'git `echo x`', 'git status $X'):
            r = bash(c, allow=['git', 'P=pu'])
            self.assertEqual((r['verdict'], r['reason']), ('refuse', 'push'), c)
        self.assertEqual(bash('echo $HOME', allow=['echo'])['reason'], 'parse')

    def test_unclosed_quote(self):
        """TASK-061 AC5: an unclosed quote gives parse; with git and push in it, push."""
        r = bash('echo "a')
        self.assertEqual((r['verdict'], r['reason'], r['record']['evidence_type']), ('refuse', 'parse', 'shell_not_allowed'))
        r = bash('git push "a')
        self.assertEqual((r['verdict'], r['reason']), ('refuse', 'push'))

    def test_no_push_passes(self):
        """TASK-061 AC5, TASK-061 AC6: git status with an allowlist entry "git status" is allowed."""
        r = bash('git status')
        self.assertEqual((r['verdict'], r['reason'], r['record']), ('allow', 'allowlist', None))
        r = call('PowerShell', {'command': 'git status'})
        self.assertEqual(r['verdict'], 'allow')


class Unsure(unittest.TestCase):
    def test_substitutions_refused(self):
        """TASK-061 AC5, TASK-061 AC6 (D-1223 F9; the form B1 of D-1219): a substitution or an expansion, with no
        literal git word, is refused, reason parse, under the entry its first word needs."""
        for c, allow in (('python -m pytest "$(G=gi;${G}t push)"', ['python -m pytest']),
                         ('python -m pytest "$($(printf gi)t push)"', ['python -m pytest']),
                         ('python -m pytest "`G=gi;H=t;$G$H push`"', ['python -m pytest']),
                         ('bash -c "G=gi;\\${G}t push"', ['bash']),
                         ('echo "$(rm x)"', ['echo']),
                         ('echo "$X"', ['echo']),
                         ('echo ${X}', ['echo'])):
            r = bash(c, allow=allow)
            self.assertEqual((r['verdict'], r['reason'], r['record']['evidence_type']),
                             ('refuse', 'parse', 'shell_not_allowed'), c)
        self.assertEqual(bash("echo '$X'", allow=['echo'])['reason'], 'parse')

    def test_escaped_quote_refused(self):
        """TASK-061 AC5, TASK-061 AC6 (D-1223 F9; the form B2 of D-1219): a backslash before a quote, in bash and in
        PowerShell, is refused, reason parse."""
        r = bash('git status \\"; rm x # "', allow=['git status'])
        self.assertEqual((r['verdict'], r['reason']), ('refuse', 'parse'))
        r = call('PowerShell', {'command': 'echo "a\\" ; rm x ; echo \\"b"'}, allow=['echo'])
        self.assertEqual((r['verdict'], r['reason']), ('refuse', 'parse'))
        r = bash("echo it\\'s", allow=['echo'])
        self.assertEqual((r['verdict'], r['reason']), ('refuse', 'parse'))

    def test_comments_refused(self):
        """TASK-061 AC5, TASK-061 AC6 (D-1223 F9; the form N1 of D-1220): a "#" outside quotes, "<#" included, is
        refused, reason parse, in bash and in PowerShell, and so is a "#" inside quotes."""
        for tool, c in (('Bash', 'echo hi # "\nrm x\n# "'), ('PowerShell', 'echo hi # "\nrm x\n# "'),
                        ('PowerShell', 'echo <# " #> ; rm x ; echo <# " #>'), ('Bash', 'echo a#b')):
            r = call(tool, {'command': c}, allow=['echo'])
            self.assertEqual((r['verdict'], r['reason']), ('refuse', 'parse'), c)
        self.assertEqual(bash('echo "a#b"', allow=['echo'])['reason'], 'parse')

    def test_typographic_quotes_refused(self):
        """TASK-061 AC5, TASK-061 AC6 (D-1223 F9; the form N2 of D-1220): a typographic quote mark anywhere is
        refused, reason parse."""
        for q in '\u2018\u2019\u201a\u201b\u201c\u201d\u201e':
            r = call('PowerShell', {'command': 'echo "a' + q + ' ; rm x ; echo ' + q + 'b"'}, allow=['echo'])
            self.assertEqual((r['verdict'], r['reason']), ('refuse', 'parse'), ascii(q))

    def test_lone_line_breaks_refused(self):
        """TASK-061 AC5, TASK-061 AC6 (D-1223 F9): a lone carriage return, a vertical tab, a form feed and the Unicode
        line breaks are refused, reason parse; a carriage return right before a newline is not."""
        for sep in ('\r', '\v', '\f', '\u2028', '\u2029', '\u0085'):
            r = call('PowerShell', {'command': 'git status' + sep + 'rm x'}, allow=['git status'])
            self.assertEqual((r['verdict'], r['reason']), ('refuse', 'parse'), ascii(sep))
        self.assertEqual(bash('git status\r\n')['verdict'], 'allow')

    def test_safe_set(self):
        """TASK-061 AC5, TASK-061 AC6 (D-1223 F9): each character outside the safe set refuses, reason parse, even under
        an entry that admits the words; texts of the safe set reach the allowlist."""
        for ch in '\'"\\$`%#<>{}@*?!~^[]\u00a0\u00e9':
            r = bash('echo hi ' + ch, allow=['echo'])
            self.assertEqual((r['verdict'], r['reason'], r['record']['evidence_type']),
                             ('refuse', 'parse', 'shell_not_allowed'), ascii(ch))
        # D-1228 (R5's case): balanced quotes alone, with no other character outside the set, are refused too
        for c in ('echo "a"', "echo 'a'"):
            r = bash(c, allow=['echo'])
            self.assertEqual((r['verdict'], r['reason']), ('refuse', 'parse'), c)
        for c in ('git status', 'git log -n 3 --format=oneline', 'python tests/run_tests.py && git status',
                  'git diff a/b.py,c.py x:y +z', '(git status) | git status ; git status & git status'):
            self.assertEqual(bash(c, allow=['git', 'python tests/run_tests.py'])['verdict'], 'allow', c)

    def test_here_documents_and_continuations_refused(self):
        """TASK-061 AC5, TASK-061 AC6 (D-1223 F9; the form H1 of D-1223): here-documents, here-strings, the stop-parsing
        token and a backslash before a line break are refused, reason parse."""
        for tool, c, allow in (('Bash', "echo <<EOF\necho it's\nEOF\nrm x\necho 'z", ['echo']),
                               ('Bash', 'echo <<\'EOF\'\necho "\nEOF\nrm x\necho "', ['echo']),
                               ('Bash', 'git pu\\\nsh origin', ['git', 'sh']),
                               ('PowerShell', 'python -m pytest --% "; rm x; "', ['python -m pytest']),
                               ('PowerShell', "echo @'\nx\n'@ ; echo ok", ['echo']),
                               ('PowerShell', 'git @a', ['git'])):
            r = call(tool, {'command': c}, allow=allow)
            self.assertEqual((r['verdict'], r['reason']), ('refuse', 'parse'), c)


class Allowlist(unittest.TestCase):
    def test_entries(self):
        """TASK-061 AC6: each simple command must start with an entry's words; an empty allowlist refuses every call."""
        self.assertEqual(bash('python tests/run_tests.py && git status')['verdict'], 'allow')
        r = bash('git status && rm -rf x')
        self.assertEqual((r['verdict'], r['reason'], r['record']['refers_to']), ('refuse', 'allowlist', 'rm -rf x'))
        self.assertEqual(bash('git')['verdict'], 'refuse')
        r = bash('git status', allow=[])
        self.assertEqual((r['verdict'], r['reason']), ('refuse', 'allowlist'))
        r = bash('echo ' + 'a' * 500)
        self.assertEqual(len(r['record']['refers_to']), claude_code.REFERS_MAX)

    def test_empty_command_uncovered(self):
        """TASK-061 AC2, TASK-061 AC6: an empty or blank command is uncovered, input (a blank command is read as one
        that is missing)."""
        self.assertEqual(bash('   ')['verdict'], 'uncovered')

    def test_separators_only_refused(self):
        """TASK-061 AC6 (D-1228 F10): a text of separators only holds no simple command and is refused, reason parse,
        with an empty allowlist and with one that admits echo."""
        for c in (';', '&&', '( )', ' ; ; ', ';\n;', '|', '()'):
            for allow in ([], ['echo']):
                r = bash(c, allow=allow)
                self.assertEqual((r['verdict'], r['reason'], r['record']['evidence_type'], r['record']['refers_to']),
                                 ('refuse', 'parse', 'shell_not_allowed', c), (c, allow))


class Record(unittest.TestCase):
    def test_record_form(self):
        """TASK-061 AC7: exactly the record keys, passing check_payload, and the recorder's words."""
        r = write('C:/elsewhere/a.md')
        rec = r['record']
        self.assertEqual(set(rec), {'record_id', 'fact_kind', 'source_class', 'outcome', 'blocking_kind', 'recorder',
                                    'subject', 'evidence_type', 'refers_to'})
        self.assertEqual((rec['fact_kind'], rec['source_class'], rec['outcome'], rec['blocking_kind']),
                         ('observation', 'deterministic_tool_local', 'blocking', 'violation'))
        self.assertEqual(rec['recorder'], claude_code.RECORDER + ', for ' + REC)
        self.assertEqual(rec['subject'], TASK)
        self.assertEqual(records.check_payload('record.added', rec), [])

    def test_record_findings_refuse(self):
        """TASK-061 AC7: a record that check_payload refuses gives refuse, reason record, no record."""
        r = claude_code._refuse('write', 'write_set', {'record_id': 'x'})
        self.assertEqual((r['verdict'], r['reason'], r['record']), ('refuse', 'record', None))
        self.assertTrue(r['findings'])


class Results(unittest.TestCase):
    def test_keys_and_values(self):
        """TASK-061 AC8: exactly the result keys, with values from the named sets."""
        for r in (write('C:/proj/repo/docs/notes/a.md'), write('C:/x'), bash('git push'), call('Read', {}),
                  call('Agent', {}), write('x', root='')):
            self.assertEqual(tuple(sorted(r)), tuple(sorted(claude_code.RESULT_KEYS)))
            self.assertIn(r['verdict'], claude_code.VERDICTS)
            self.assertIn(r['reason'], claude_code.REASONS)
            self.assertEqual(r['record'] is not None, r['verdict'] == 'refuse' and r['reason'] not in ('argument', 'record'))

    def test_no_exception_escapes(self):
        """TASK-061 AC8: an exception inside judge becomes uncovered, input, with its type."""
        class Bad(dict):
            def get(self, key, default=None):
                raise RuntimeError('boom')
        r = claude_code.judge(Bad(), ROOT, TASK, WS, ALLOW, RID, REC)
        self.assertEqual((r['verdict'], r['reason']), ('uncovered', 'input'))
        self.assertIn('RuntimeError', r['findings'][0])


class Purity(unittest.TestCase):
    def test_imports_calls_and_docstring(self):
        """TASK-061 AC9, TASK-061 AC10, amended by the contract of TASK-401 (its AC1): only the standard library and
        records, governor and scope_drift; no open, process, clock, environment, link resolution, exec or eval; no
        assert; the docstring's statements."""
        text = SRC.read_text(encoding='utf-8')
        tree = ast.parse(text)
        mods = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                mods.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                mods.add(node.module + ':' + ','.join(a.name for a in node.names))
            self.assertNotIsInstance(node, ast.Assert)
        self.assertEqual(mods, {'re', 'aieos_bootstrap:governor', 'aieos_bootstrap:records',
                                'aieos_bootstrap:scope_drift'})
        ids = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        attrs = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        for bad in ('open', 'exec', 'eval', 'compile', '__import__', 'subprocess', 'os', 'time', 'datetime',
                    'importlib', 'pathlib', 'socket', 'urllib'):
            self.assertNotIn(bad, ids, bad)
        for bad in ('system', 'popen', 'environ', 'getenv', 'realpath', 'readlink', 'resolve', 'urlopen', 'now',
                    'run', 'Popen'):
            self.assertNotIn(bad, attrs, bad)
        doc = ast.get_docstring(tree)
        for words in ('unmeasured', 'D-1202', 'D-1203', '"uncovered" is never "allow"', 'not judged against the write-set',
                      'Pushes by other means', 'supported live only for Bash', 'Links and junctions are not resolved',
                      'matcher "*"', 'passes no cwd', 'admits whatever that code does', 'D-1223 F9',
                      'supersedes the form-by-form rules F5 to F8', 'no quoted argument at all', 'case-sensitively',
                      'reserved device names', 'redaction', 'A blank command is "uncovered"', 'an alternate data stream',
                      'D-1228 F10', 'A text of separators only', 'in any letter case', 'their meanings differ',
                      'entry holding a character outside the set never', 'help.autocorrect',
                      'get_work_order and query are not in the observed read-set'):
            self.assertIn(words, doc, words)
        self.assertNotIn('.aieos', text)

    def test_own_text(self):
        """TASK-061 AC11: every test function of the three modules names a TASK-061 AC in its docstring, and no test
        value is a path of a user folder or a command of this project's own hooks."""
        tests = pathlib.Path(__file__).resolve().parents[1]
        for rel in ('unit/test_claude_code.py', 'integration/test_claude_code_inputs.py',
                    'property/test_claude_code_properties.py'):
            text = (tests / rel).read_text(encoding='utf-8')
            tree = ast.parse(text)
            for fn in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith('test')]:
                self.assertRegex(ast.get_docstring(fn) or '', r'TASK-061 AC[0-9]+', fn.name)
                self.assertNotRegex(ast.get_docstring(fn) or '', r'TASK-(?!061 )[0-9]+ AC[0-9]+', fn.name)
            # the words are built from parts, so that this module's own text does not hold them
            for bad in ('Us' + 'ers', 'App' + 'Data', '.cla' + 'ude/', '.cla' + 'ude\\','aieos_' + 'bash_guard', 'aieos_' + 'callform_guard',
                        'aieos_' + 'textblock_guard'):
                self.assertNotIn(bad, text, (rel, bad))


class McpTools(unittest.TestCase):
    """The exact-name allow of the seven tools of the MCP server "aieos" (task TASK-135, its contract AC1 to AC3)."""
    NAMES = ('status', 'acknowledge', 'ask', 'report', 'handoff', 'get_work_order', 'query')

    def test_the_seven_names_are_allowed(self):
        """TASK-061 AC2, amended by the contract of TASK-135 (its AC1): each of the seven names gives allow, concern
        "mcp", reason "mcp", no finding and no record, whatever tool_input holds."""
        self.assertEqual(claude_code.MCP_TOOLS, tuple('mcp__aieos__' + n for n in self.NAMES))
        for tool in claude_code.MCP_TOOLS:
            for inp in ({}, {'ref': 'x'}, {'file_path': 'C:/elsewhere/x'}):
                r = call(tool, inp)
                self.assertEqual(r, {'verdict': 'allow', 'concern': 'mcp', 'reason': 'mcp', 'findings': [], 'record': None}, tool)
        self.assertIn('mcp', claude_code.REASONS)

    def test_a_wrong_argument_is_refused_before_the_name(self):
        """TASK-061 AC1 (task TASK-171, DEF-0135 finding 1): a name of the server with a wrong argument of the judge
        is refused for the argument, so the argument findings come before the allow of the names."""
        for kw in (dict(root='relative\\root'), dict(task='TASK-x'), dict(ws=[])):
            r = call(claude_code.MCP_TOOLS[0], {}, **kw)
            self.assertEqual((r['verdict'], r['reason'], r['record']), ('refuse', 'argument', None), kw)

    def test_the_names_are_those_of_the_tools_list(self):
        """TASK-061 AC2 (task TASK-171, DEF-0135 finding 3): the names of the server's tools/list answer, prefixed,
        are the names of claude_code.MCP_TOOLS."""
        from aieos_bootstrap import mcp_server
        answer = mcp_server.handle('{"jsonrpc": "2.0", "id": 1, "method": "tools/list"}', {}, lambda: None)
        names = tuple('mcp__aieos__' + t['name'] for t in answer['result']['tools'])
        self.assertEqual(names, claude_code.MCP_TOOLS)

    def test_near_misses_stay_uncovered(self):
        """TASK-061 AC2, amended by the contract of TASK-135 (its AC2): another server, another case, a suffix, a
        prefix only, an empty tool part, a space, a bare tool name and a tool the server does not have stay uncovered,
        reason tool, no record."""
        misses = ['mcp__other__status', 'mcp__aieos2__status', 'mcp__aieos_x__status', 'MCP__aieos__status',
                  'mcp__AIEOS__status', 'mcp__aieos__Status', 'mcp__aieos__GET_WORK_ORDER', 'mcp__aieos__status2',
                  'mcp__aieos__status_', 'mcp__aieos__status ', 'mcp__aieos__status\n', ' mcp__aieos__status',
                  'mcp__aieos', 'mcp__aieos__', 'mcp__', 'mcp__aieos____', 'status', 'get_work_order', 'Status',
                  'mcp__aieos__write', 'mcp__aieos__exec', 'mcp__aieos__status__query', 'mcp__aieos__st', '']
        for tool in misses:
            r = call(tool, {})
            self.assertEqual((r['verdict'], r['concern'], r['reason'], r['record']), ('uncovered', None, 'tool', None), repr(tool))
        for tool in (None, 7, b'mcp__aieos__status', ['mcp__aieos__status']):
            self.assertEqual(call(tool, {})['verdict'], 'uncovered', repr(tool))
        r = claude_code.judge({'tool_name': 'mcp__aieos__status', 'tool_input': 'x'}, ROOT, TASK, WS, ALLOW, RID, REC)
        self.assertEqual((r['verdict'], r['reason']), ('uncovered', 'tool'))
        r = claude_code.judge({'tool_name': 'mcp__aieos__status'}, ROOT, TASK, WS, ALLOW, RID, REC)
        self.assertEqual((r['verdict'], r['reason']), ('uncovered', 'tool'))

    def test_other_verdicts_are_unchanged(self):
        """TASK-061 AC2, amended by the contract of TASK-135 (its AC2): Read, Grep, Glob, Write, Edit, Bash, PowerShell,
        TodoWrite, MultiEdit and a relative path keep the verdicts they had at the base."""
        inside = 'C:/proj/repo/docs/notes/a.md'
        table = [(call('Read', {'file_path': 'C:/elsewhere/x'}), ('allow', 'read', 'read')),
                 (call('Grep', {'pattern': 'x'}), ('allow', 'read', 'read')),
                 (call('Glob', {'pattern': '*'}), ('allow', 'read', 'read')),
                 (call('Write', {'file_path': inside, 'content': 'x'}), ('allow', 'write', 'write_set')),
                 (call('Edit', {'file_path': inside, 'old_string': 'a', 'new_string': 'b'}), ('allow', 'write', 'write_set')),
                 (write('C:/proj/repo/src/other.py'), ('refuse', 'write', 'write_set')),
                 (call('Write', {'file_path': 'docs/notes/a.md', 'content': 'x'}), ('uncovered', 'write', 'path')),
                 (bash('git status'), ('allow', 'shell', 'allowlist')),
                 (call('PowerShell', {'command': 'git status'}), ('allow', 'shell', 'allowlist')),
                 (bash('git push'), ('refuse', 'shell', 'push')),
                 (bash('rm -rf x'), ('refuse', 'shell', 'allowlist')),
                 (call('TodoWrite', {'todos': []}), ('uncovered', None, 'tool')),
                 (call('MultiEdit', {'file_path': inside}), ('uncovered', None, 'tool'))]
        for r, want in table:
            self.assertEqual((r['verdict'], r['concern'], r['reason']), want)

    def test_the_tuple_equals_the_server(self):
        """TASK-061 AC2, amended by the contract of TASK-135 (its AC2): MCP_TOOLS equals "mcp__aieos__" plus each tool name
        of mcp_server, in its order, and the server's name is "aieos", so the tuple cannot drift from the server."""
        from aieos_bootstrap import mcp_server
        self.assertEqual(claude_code.MCP_TOOLS, tuple('mcp__' + mcp_server.SERVER_INFO['name'] + '__' + n for n in mcp_server.TOOL_NAMES))
        self.assertEqual(mcp_server.SERVER_INFO['name'], 'aieos')
        self.assertEqual(len(set(claude_code.MCP_TOOLS)), 7)


class SchemaTool(unittest.TestCase):
    """The narrow allow of ToolSearch for the schema of the seven tools of the MCP server "aieos" (task TASK-140, its contract AC2 and AC3)."""
    WANT = {'verdict': 'allow', 'concern': 'schema', 'reason': 'schema', 'findings': [], 'record': None}

    def test_a_select_of_the_seven_names_is_allowed(self):
        """TASK-061 AC2, amended by the contract of TASK-140 (its AC2): ToolSearch with a query "select:" and one or more of the seven names
        joined by commas (one name, two, all seven, a name twice), whatever else tool_input holds, gives allow, concern "schema", reason
        "schema", no finding and no record; REASONS holds "schema"."""
        for name in claude_code.MCP_TOOLS:
            self.assertEqual(call('ToolSearch', {'query': 'select:' + name}), self.WANT, name)
            self.assertEqual(call('ToolSearch', {'query': 'select:' + name, 'max_results': 5, 'other': 1}), self.WANT, name)
        pairs = ['select:' + claude_code.MCP_TOOLS[0] + ',' + claude_code.MCP_TOOLS[5],
                 'select:' + ','.join(claude_code.MCP_TOOLS),
                 'select:' + claude_code.MCP_TOOLS[2] + ',' + claude_code.MCP_TOOLS[2]]
        for q in pairs:
            self.assertEqual(call('ToolSearch', {'query': q}), self.WANT, q)
        self.assertIn('schema', claude_code.REASONS)

    def test_every_other_query_stays_uncovered(self):
        """TASK-061 AC2, amended by the contract of TASK-140 (its AC2): a keyword query, a bare "select:", a trailing, a leading and a doubled
        comma, a space around a name, another case of the prefix or of a name, an eighth name, a name of another server, a name without
        its prefix, a name followed by a line feed, a missing, empty or non-string query and a tool_input that is not a mapping give
        uncovered, reason tool, no record; so do (task TASK-174, DEF-0141 item 1) a name with an added suffix, a name with an added
        prefix and a name followed by a carriage return."""
        a = claude_code.MCP_TOOLS[0]
        b = claude_code.MCP_TOOLS[5]
        queries = ['aieos get work order', 'select:', 'select:' + a + ',', 'select:,' + a, 'select:' + a + ',,' + b, 'select: ' + a,
                   'select:' + a + ', ' + b, 'select:' + a + ' ', 'SELECT:' + a, 'Select:' + a, 'select:' + a.upper(), 'select:mcp__aieos__write',
                   'select:' + a + ',mcp__aieos__write', 'select:mcp__other__status', 'select:status', 'select:' + a + '\n', ' select:' + a,
                   'select:' + a + ';' + b, 'select:*', 'select:mcp__aieos__', '', a,
                   'select:' + a + '_more', 'select:more_' + a, 'select:' + a + '\r']
        for q in queries:
            r = call('ToolSearch', {'query': q})
            self.assertEqual((r['verdict'], r['concern'], r['reason'], r['record']), ('uncovered', None, 'tool', None), repr(q))
        for inp in ({}, {'query': None}, {'query': 7}, {'query': [a]}, {'query': b'select:' + a.encode()}, {'q': 'select:' + a}):
            r = call('ToolSearch', inp)
            self.assertEqual((r['verdict'], r['reason'], r['record']), ('uncovered', 'tool', None), repr(inp))
        r = claude_code.judge({'tool_name': 'ToolSearch', 'tool_input': 'select:' + a}, ROOT, TASK, WS, ALLOW, RID, REC)
        self.assertEqual((r['verdict'], r['reason']), ('uncovered', 'tool'))
        r = claude_code.judge({'tool_name': 'ToolSearch'}, ROOT, TASK, WS, ALLOW, RID, REC)
        self.assertEqual((r['verdict'], r['reason']), ('uncovered', 'tool'))

    def test_the_tool_name_is_matched_exactly(self):
        """TASK-061 AC2, amended by the contract of TASK-140 (its AC2): another case of the tool name, a suffix, a space and a similar name
        give uncovered, reason tool, even with an allowed query."""
        q = 'select:' + claude_code.MCP_TOOLS[0]
        for tool in ('toolsearch', 'TOOLSEARCH', 'ToolSearch ', ' ToolSearch', 'ToolSearch2', 'ToolSearchX', 'Tool_Search', 'WebSearch'):
            r = call(tool, {'query': q})
            self.assertEqual((r['verdict'], r['concern'], r['reason'], r['record']), ('uncovered', None, 'tool', None), repr(tool))

    def test_the_names_accepted_are_the_tuple_of_the_server(self):
        """TASK-061 AC2, amended by the contract of TASK-140 (its AC2): the names that the rule accepts are exactly those of claude_code.MCP_TOOLS,
        which equal "mcp__aieos__" plus each tool name of mcp_server; a name of the server that it does not have is not accepted."""
        from aieos_bootstrap import mcp_server
        for n in mcp_server.TOOL_NAMES:
            self.assertEqual(call('ToolSearch', {'query': 'select:mcp__aieos__' + n}), self.WANT, n)
        self.assertEqual(claude_code.MCP_TOOLS, tuple('mcp__aieos__' + n for n in mcp_server.TOOL_NAMES))
        self.assertEqual(call('ToolSearch', {'query': 'select:mcp__aieos__nothing'})['verdict'], 'uncovered')

    def test_the_other_verdicts_do_not_change(self):
        """TASK-061 AC2, amended by the contract of TASK-140 (its AC2): the verdicts of Read, Write, Bash, an mcp__ name of the server, another
        server's name, WebFetch and MultiEdit are those that they had before the rule."""
        inside = 'C:/proj/repo/docs/notes/a.md'
        table = [(call('Read', {'file_path': 'C:/elsewhere/x'}), ('allow', 'read', 'read')),
                 (call('Write', {'file_path': inside, 'content': 'x'}), ('allow', 'write', 'write_set')),
                 (bash('git status'), ('allow', 'shell', 'allowlist')),
                 (call('mcp__aieos__status', {}), ('allow', 'mcp', 'mcp')),
                 (call('mcp__other__status', {}), ('uncovered', None, 'tool')),
                 (call('WebFetch', {'url': 'x'}), ('uncovered', None, 'tool')),
                 (call('MultiEdit', {'file_path': inside}), ('uncovered', None, 'tool'))]
        for r, want in table:
            self.assertEqual((r['verdict'], r['concern'], r['reason']), want)


if __name__ == '__main__':
    unittest.main()
