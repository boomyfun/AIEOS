"""The test-to-AC listing of gov-AIEOS (task TASK-022; specification 4 revision 3, section 6 item 2; concept lines 730
and 781: every acceptance criterion maps to evidence, and a test declares the criterion it proves).

``listing`` takes one task id, that task's contract as values (specification 2 section 5.1), the test files as a
mapping from a path to its source text, and every task's write set, and returns, per AC id of the contract, the tests
that name it, the tests whose naming is ambiguous, and one "untested" finding for each AC of the contract's G2 tests
gate that no counting test names. A malformed input gives one "malformed" finding and nothing else (fail closed); a
failure of the process's state while a text is parsed is not a malformed input: it raises (DEF-0186, below).
The forms are checked in the order of the inputs: task_id, the contract, every test path's form, then each source in
sorted path order, then the write sets; so a bad path form at a late path is reported before a bad source at an earlier one.

The naming rules are the decision agent's reading (decision D-529 C2), not the specification's words, which say only
that "A test names the ACs it stands for in its name or docstring":
- A test is a function whose name starts with "test", at a module's top level or directly in a top-level class. It
  names ACs only by its own name and its own docstring; module docstrings, class docstrings and comments do not count.
- Only the last binding of a name counts, in the module's scope and in the body of each top-level class (task TASK-178;
  decision D-536 C2: the last definition only). A direct def whose name starts with "test" binds the name to that test,
  and a direct class binds its name to that class and its tests; every later binding of the name discards what the name
  held: a def or a class, an assignment, an augmented or annotated assignment with a value, a del, a walrus, an import,
  a for, with, except or match target, a type alias statement, and any binding, def or class inside a compound statement
  of the same scope, whether or not it runs. Bindings inside the body of a function, a class or a lambda are another
  scope's, and so are a comprehension's own targets. A star import at module level discards everything bound before it.
  Where the text cannot tell whether a binding runs, the earlier content is discarded (the safe side: the criterion is
  reported untested). Not followed: a binding made at run time (a global statement inside a function, a code object
  changed other than by an attribute store, gc, importlib.reload, a decorator's returned object on a module-level test
  function, a module name or an attribute name computed at run time (an attribute name held in a variable included),
  ctypes, a star import that rebinds the name unittest).
- A top-level class's tests count only when the text of its module and of the test files shows none of what follows
  (task TASK-184; decisions D-8010 C7, D-8032, D-8036 and D-8046). A class is not counted when a base of it is
  neither unittest.<Name> nor the bare name of an earlier top-level class of the module that has such bases only, has
  no decorator but a skip below, and is bound once in the module's scope, with no star import between the two (a class
  with no base passes); when its name is used anywhere in its module (an ast.Name, its own body included) other than
  as a whole base of a class statement; or when it has a decorator other than skip, skipIf, skipUnless and
  expectedFailure written as unittest.<name>. A function named test* in a class with any other decorator is not
  counted.
  No class of a module counts when the module holds: a class statement with a keyword; a name, an attribute or an
  imported name or module part setattr, delattr, globals, vars, locals, exec, eval, __dict__, __setattr__,
  __delattr__, __bases__, __mro__, __subclasses__, __builtins__, builtins, __import__, import_module,
  __init_subclass__ (a def of that name included), _getframe, currentframe, f_locals, f_globals or f_back; an
  attribute named modules, or modules or * imported from sys; a getattr call whose first argument starts, through
  attributes, subscripts and calls, at an imported name, or whose second argument is the string of a listed name or
  "modules"; a call of an attribute named object or multiple (patch.object and patch.multiple under any name) any of
  whose arguments or keyword values holds, anywhere inside it, a string starting "test", or that has a keyword name
  starting "test"; an assignment, augmented assignment or del of an attribute named __code__ or whose name starts
  with "test", or of an attribute of unittest; an import anywhere in the module that binds the name unittest other
  than "import unittest", "import unittest.<sub>" with no alias, or "import unittest as unittest"; or a top-level
  statement other than an import that binds the name unittest outside a function, class or lambda body.
  No class of a module counts when a test file of the mapping, the module itself included, imports it by its file
  name, or holds a string with no "/" and not ending ".py" one of whose dot-separated parts is that file name.
  A skipped test still counts: the listing records a claim, not a run. Module-level test functions are not touched by
  these rules.
- A qualified mention, "TASK-" with three digits, one space and an AC id, in the docstring counts for that task, in
  any test file; a docstring may name several.
- A bare mention, an AC id in the docstring outside a qualified mention or a name part "ac<digits>", counts only when
  the test's name and docstring name no task id, and then only for a task whose write set lists the test's path; if
  the write sets of more than one task list it, it counts for none and the test is listed as ambiguous.
- A task id is "TASK-" with exactly three digits, in upper case; "TASK-0221" or "task-022" is not one, so a bare mention
  beside it still counts.
- Write-set paths are checked only as non-empty strings; a path in another form, such as one with backslash separators,
  matches no test.

``listing_record`` returns, when there are findings, the one record of specification 2 section 6.2 in section 6 item
1's form: an observation with outcome blocking and blocking_kind other. It returns the record; it writes and appends
nothing. An element of findings that is not a finding as listing gives it (a dict with exactly kind, one of KINDS, and
ref and detail, non-empty strings) raises ValueError (task TASK-178).

Limits (TASK-022 AC6 and AC9):
- "a name-based mapping shows that a test claims an AC, not that it tests it" (specification 4 section 6). The
  listing is evidence of mapping, not of correctness.
- The module decides no acceptance and no execution and refuses no approval. It settles neither how a corrected
  contract or new tests clear such a record nor a record key for the ACs a gate covers (DEF-0042 points 7 and 8).
  There is no caller in the core and no reader of contract or test files.
- It reads no file, no clock and no environment, and makes no process, network or model call (INV-001 to INV-003).
  It builds syntax trees with ast.parse and runs none of the code it reads.
- It needs Python 3.10 or later (it reads match patterns). The int-digit limit of the key below exists only where the
  interpreter has sys.get_int_max_str_digits (the worker's reading: Python 3.11 and later, and 3.10 from 3.10.7);
  where it has not, the key holds None for it.
- What a source text gives (its syntax tree, the tree's nodes, the file names they reach and its tests) is kept in the
  process, by the exact text, so a later listing over the same texts does not parse or walk them again (TASK-226,
  DEF-0161); the kept entries are dropped together when they would exceed 4096 entries, one for each text and state,
  and hold their memory until then. Only a str of exactly that type is kept or answered from what is kept. Reading
  each listed test's docstring against each task stays per call.
- A text that does not parse is not kept: it is parsed again at each listing, with every warning ignored, and a failure
  of the process's state while parsing (RecursionError, MemoryError) reaches the caller instead of making the text
  malformed (DEF-0186). A kept entry is keyed by the text and by the int-digit limit and the recursion limit in force
  when it was made, so it answers only in that state; it is not kept when either limit changed during the parse. The
  int-digit limit changes what ast.parse answers for a long decimal literal (measured on Python 3.14.0 by the probe of
  DEF-0186); the recursion limit is keyed as a precaution. What the keys do not cover: a kept entry can answer at a
  call depth where a fresh parse would raise RecursionError, and where a fresh parse would raise MemoryError; that
  changes whether an error is raised, never whether a text parses. Not followed: a limit changed and restored inside
  one parse by another thread, and a replaced ast.parse that returns a tree. A first caller in the core or in the CI
  takes these cases up.
"""

import ast
import hashlib
import re
import sys
import warnings

from aieos_bootstrap import ac_coverage, records

KINDS = ('malformed', 'untested')
SOURCE_CLASSES = ('deterministic_tool_local', 'deterministic_tool_external_ci')
_TASK = re.compile(r'TASK-[0-9]{3}')
_TASK_IN = re.compile(r'\bTASK-[0-9]{3}\b')
_QUALIFIED = re.compile(r'\bTASK-([0-9]{3}) (AC[0-9]+[a-z]?)\b')
_BARE = re.compile(r'\bAC[0-9]+[a-z]?\b')
_NAME_PART = re.compile(r'ac([0-9]+[a-z]?)')
_AC = re.compile(r'AC[0-9]+[a-z]?')
_VERSION = re.compile(r'v[0-9]+')
_SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
# TASK-184: the names through which a module can reach a class or change one, and the decorators that leave a class.
_FORMS = frozenset({'setattr', 'delattr', 'globals', 'vars', 'locals', 'exec', 'eval', '__dict__', '__setattr__',
                    '__delattr__', '__bases__', '__mro__', '__subclasses__', '__builtins__', 'builtins', '__import__',
                    'import_module', '__init_subclass__',
                    '_getframe', 'currentframe', 'f_locals', 'f_globals', 'f_back'})
_SKIPS = frozenset({'skip', 'skipIf', 'skipUnless', 'expectedFailure'})


def _text(value):
    return isinstance(value, str) and value != ''


def _full(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def _finding(kind, ref, detail):
    return {'kind': kind, 'ref': ref, 'detail': detail}


def _path_form(path):
    return _text(path) and '\\' not in path and not path.startswith('/')


def _parse(source):
    """The syntax tree of a source text, or None when the text does not parse (TASK-022 AC1; decision D-531 C3). The
    parse runs with every warning ignored, so a warnings filter of the caller (error, for one) cannot turn a text that
    parses into one that does not. Only the text's own failures, a SyntaxError (an IndentationError and a TabError
    included) and a ValueError (a null byte before Python 3.12, or a text that cannot be encoded), make it malformed; a
    failure of the process's state (RecursionError, MemoryError and the like) is not caught and reaches the caller
    (DEF-0186)."""
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        try:
            return ast.parse(source)
        except (SyntaxError, ValueError):
            return None


def _bound(node):
    """The names that a node of a scope binds in that scope, "*" for a star import (TASK-178 AC1). The walk does not
    enter the body of a function, a class or a lambda, nor a comprehension's own targets."""
    names = []
    pending = [node]
    while pending:
        item = pending.pop()
        if isinstance(item, _SCOPES):
            names.append(item.name)
            pending.extend(c for c in ast.iter_child_nodes(item) if c not in item.body)
            continue
        if isinstance(item, ast.Lambda):
            pending.append(item.args)
            continue
        if isinstance(item, ast.comprehension):
            pending.append(item.iter)
            pending.extend(item.ifs)
            continue
        if isinstance(item, ast.AnnAssign) and item.value is None:
            continue
        if isinstance(item, ast.Name) and isinstance(item.ctx, (ast.Store, ast.Del)):
            names.append(item.id)
        elif isinstance(item, ast.alias):
            names.append(item.asname or item.name.split('.')[0])
        elif isinstance(item, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar)) and item.name:
            names.append(item.name)
        elif isinstance(item, ast.MatchMapping) and item.rest:
            names.append(item.rest)
        pending.extend(ast.iter_child_nodes(item))
    return names


def _last(body):
    """The direct defs and classes of a scope that are the last binding of their name, by name (TASK-178 AC1). Every
    later binding of a name discards what the name held, and a star import discards everything bound before it."""
    held = {}
    for node in body:
        for name in _bound(node):
            if name == '*':
                held.clear()
            else:
                held.pop(name, None)
        if isinstance(node, _SCOPES):
            held[node.name] = node
    return held


def _root(node):
    """The name an expression starts at, through attributes, subscripts and calls, or None."""
    while isinstance(node, (ast.Attribute, ast.Subscript, ast.Call)):
        node = node.func if isinstance(node, ast.Call) else node.value
    return node.id if isinstance(node, ast.Name) else None


def _reach(nodes):
    """The file names a tree's nodes can reach (TASK-184): the last part of every module name, every imported name, and
    the dot-separated parts of every string that holds no "/" and does not end ".py"."""
    out = set()
    for node in nodes:
        if isinstance(node, ast.Constant):
            if isinstance(node.value, str) and '/' not in node.value and not node.value.endswith('.py'):
                out.update(node.value.split('.'))
        elif isinstance(node, ast.Import):
            out.update(a.name.split('.')[-1] for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            out.update(a.name for a in node.names)
            if node.module:
                out.add(node.module.split('.')[-1])
    return out


def _strings(nodes):
    return [n.value for n in nodes if isinstance(n, ast.Constant) and isinstance(n.value, str)]


def _reaches(call, imported):
    """True for a getattr call on an imported name or with the string of a listed name, and for a call of an attribute
    object or multiple given a test name anywhere in its arguments (TASK-184; decision D-8046)."""
    f = call.func
    called = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else None)
    if called == 'getattr' and call.args:
        if _root(call.args[0]) in imported:
            return True
        return bool((_FORMS | {'modules'}).intersection(_strings(call.args[1:2])))
    if isinstance(f, ast.Attribute) and called in ('object', 'multiple'):
        words = [k.arg for k in call.keywords if k.arg]
        for given in call.args + [k.value for k in call.keywords]:
            words += _strings(ast.walk(given))
        return any(w.startswith('test') for w in words)
    return False


def _unsettled(tree, nodes):
    """True when the module holds a form that makes none of its classes count (TASK-184; the module docstring)."""
    imported = set()
    for node in nodes:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            source = (node.module or '') if isinstance(node, ast.ImportFrom) else ''
            for a in node.names:
                imported.add(a.asname or a.name.split('.')[0])
                if _FORMS.intersection(a.name.split('.') + source.split('.') + [a.asname]):
                    return True
                if source == 'sys' and a.name in ('modules', '*'):
                    return True
                if (a.asname or a.name.split('.')[0]) == 'unittest':
                    package = isinstance(node, ast.Import) and a.name.split('.')[0] == 'unittest'
                    if not (package and (a.asname is None or a.name == 'unittest')):
                        return True
    for node in tree.body:
        if not isinstance(node, (ast.Import, ast.ImportFrom)) and 'unittest' in _bound(node):
            return True
    for node in nodes:
        if isinstance(node, ast.Name) and node.id in _FORMS:
            return True
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == '__init_subclass__':
            return True
        if isinstance(node, ast.ClassDef) and node.keywords:
            return True
        if isinstance(node, ast.Attribute):
            if node.attr in _FORMS or node.attr == 'modules':
                return True
            if isinstance(node.ctx, (ast.Store, ast.Del)):
                if node.attr.startswith('test') or node.attr == '__code__' or _root(node) == 'unittest':
                    return True
        if isinstance(node, ast.Call) and _reaches(node, imported):
            return True
    return False


def _used(nodes):
    """Every name a module uses as an ast.Name other than as a whole base of a class statement (TASK-184)."""
    bases = {id(base) for node in nodes if isinstance(node, ast.ClassDef) for base in node.bases
             if isinstance(base, ast.Name)}
    return {node.id for node in nodes if isinstance(node, ast.Name) and id(node) not in bases}


def _plain(node):
    """True when a class or a function has no decorator but unittest's skips (TASK-184)."""
    for decorator in node.decorator_list:
        f = decorator.func if isinstance(decorator, ast.Call) else decorator
        if not (isinstance(f, ast.Attribute) and f.attr in _SKIPS and isinstance(f.value, ast.Name)
                and f.value.id == 'unittest'):
            return False
    return True


def _based(tree):
    """The top-level class statements whose bases the module's text settles (TASK-184): each base is unittest.<Name> or
    the bare name of an earlier such class that is plain and bound once, with no star import after it."""
    bound = [name for node in tree.body for name in _bound(node)]
    out, settled = set(), set()
    for node in tree.body:
        if '*' in _bound(node):
            settled.clear()
        if not isinstance(node, ast.ClassDef):
            continue
        if all((isinstance(b, ast.Attribute) and isinstance(b.value, ast.Name) and b.value.id == 'unittest')
               or (isinstance(b, ast.Name) and b.id in settled) for b in node.bases):
            out.add(node)
            if _plain(node) and bound.count(node.name) == 1:
                settled.add(node.name)
    return out


def _tests(tree, imported=False, nodes=None):
    """The tests of one module as (key part, name, docstring): functions named test* at the top level or directly in a
    top-level class (TASK-022 AC2), each the last binding of its name, as is the class (TASK-178 AC1). A class's tests
    count only as the module docstring states (TASK-184); imported is True when a test file reaches this module, and
    nodes, when given, are ast.walk's nodes of the tree."""
    out = []
    funcs = (ast.FunctionDef, ast.AsyncFunctionDef)
    if not imported and nodes is None:
        nodes = list(ast.walk(tree))
    closed = imported or _unsettled(tree, nodes)
    used, based = (set(), set()) if closed else (_used(nodes), _based(tree))
    for name, node in _last(tree.body).items():
        if isinstance(node, funcs) and name.startswith('test'):
            out.append((name, name, ast.get_docstring(node) or ''))
        elif isinstance(node, ast.ClassDef) and not closed and node in based and name not in used and _plain(node):
            for part, item in _last(node.body).items():
                if isinstance(item, funcs) and part.startswith('test') and _plain(item):
                    out.append((name + '.' + part, part, ast.get_docstring(item) or ''))
    return out


def _mentions(name, doc):
    """The qualified (task, AC) pairs of a docstring, the bare AC ids of its name and docstring, and whether the name or
    docstring names a task id (TASK-022 AC2)."""
    qualified = {('TASK-' + m.group(1), m.group(2)) for m in _QUALIFIED.finditer(doc)}
    rest = _QUALIFIED.sub(' ', doc)
    bare = set(_BARE.findall(rest))
    for part in name.split('_'):
        m = _NAME_PART.fullmatch(part)
        if m:
            bare.add('AC' + m.group(1))
    names_task = _TASK_IN.search(name + '\n' + doc) is not None
    return qualified, bare, names_task


_CACHE = 4096  # more texts than a tree's test files; past it every entry is dropped (TASK-226, DEF-0161)
_SEEN = {}


def _state():
    """The two settings of the process that key a kept entry: the int-digit limit (a decimal literal over it does not
    parse; the probe of DEF-0186 measured that on Python 3.14.0; None where the interpreter has no such limit) and the
    recursion limit (keyed as a precaution: the probe showed no outcome that depends on it)."""
    digits = getattr(sys, 'get_int_max_str_digits', None)
    return (digits() if digits is not None else None, sys.getrecursionlimit())


def _entry(source):
    """For a source text, (its tree, its nodes, the file names they reach, {imported: its tests}), or None when it does
    not parse; made once per text and kept (TASK-226) when it parses, under the key (text, the int-digit limit, the
    recursion limit) in force when it was made, so a kept entry answers only in the state that made it (DEF-0186); it
    is not kept when the state read after the parse differs from the key. A text that does not parse is not kept: it is
    parsed again at each listing. A str subclass could compare equal to another text, so only an exact str is kept or
    looked up. No entry is changed after it is made but its tests per imported value, and none is returned to a caller
    of this module's public functions."""
    exact = type(source) is str
    key = (source,) + _state() if exact else None
    if exact and key in _SEEN:
        return _SEEN[key]
    tree = _parse(source)
    if tree is None:
        return None
    nodes = tuple(ast.walk(tree))
    got = (tree, nodes, frozenset(_reach(nodes)), {})
    if exact and _state() == key[1:]:
        if len(_SEEN) >= _CACHE:
            _SEEN.clear()
        _SEEN[key] = got
    return got


def _counted(entry, imported):
    """The tests of an entry's module as _tests gives them, made once per entry and imported value (TASK-226)."""
    if imported not in entry[3]:
        entry[3][imported] = tuple(_tests(entry[0], imported, entry[1]))
    return entry[3][imported]


def _input_form(task_id, contract, tests, write_sets):
    """The first form of AC1 that fails, as a malformed finding, or None; and the entry of each path's source."""
    if not _full(_TASK, task_id):
        return _finding('malformed', 'task_id', 'task_id is not TASK- followed by three digits'), None
    for f in ac_coverage.check(contract):
        if f['kind'] == 'malformed':
            return _finding('malformed', 'contract', 'the contract is malformed: ' + f['detail']), None
    if not isinstance(tests, dict):
        return _finding('malformed', 'tests', 'tests is not a mapping'), None
    for path in tests:
        if not _path_form(path):
            return _finding('malformed', 'tests', 'a test path is not a relative path with / separators'), None
    entries = {}
    for path in sorted(tests):
        source = tests[path]
        if not isinstance(source, str):
            return _finding('malformed', path, 'the source of %s is not a string' % path), None
        entry = _entry(source)
        if entry is None:
            return _finding('malformed', path, 'the source of %s does not parse' % path), None
        entries[path] = entry
    if not isinstance(write_sets, dict):
        return _finding('malformed', 'write_sets', 'write_sets is not a mapping'), None
    for task, paths in write_sets.items():
        if not _full(_TASK, task):
            return _finding('malformed', 'write_sets', 'a write_sets key is not a task id'), None
        if not (isinstance(paths, list) and all(_text(p) for p in paths)):
            return _finding('malformed', task, 'the write set of %s is not a list of non-empty strings' % task), None
    return None, entries


def listing(task_id, contract, tests, write_sets):
    """The test-to-AC listing of specification 4 section 6 item 2 for one task (TASK-022 AC1 to AC4): a mapping with
    the keys named (each AC id of the contract to the sorted keys of the tests that name it for task_id), ambiguous (the
    sorted keys of the tests listed as ambiguous for task_id) and findings (one "untested" finding per AC of the G2
    tests gate that no counting test names, in plan and args order). A malformed input gives named {}, ambiguous []
    and exactly one malformed finding; a failure of the process's state while a source is parsed (RecursionError,
    MemoryError) is not a malformed input and is raised (DEF-0186). The input is not changed."""
    bad, entries = _input_form(task_id, contract, tests, write_sets)
    if bad is not None:
        return {'named': {}, 'ambiguous': [], 'findings': [bad]}
    acs = [next(iter(item)) for item in contract['acceptance_criteria']]
    owners = {}
    for task, paths in write_sets.items():
        for p in paths:
            owners.setdefault(p, set()).add(task)
    named = {ac: set() for ac in acs}
    ambiguous = set()
    reached = set()
    for entry in entries.values():
        reached |= entry[2]
    for path in sorted(entries):
        own = owners.get(path, set())
        imported = path.rsplit('/', 1)[-1].split('.')[0] in reached
        for part, name, doc in _counted(entries[path], imported):
            key = path + '::' + part
            qualified, bare, names_task = _mentions(name, doc)
            counted = {ac for (task, ac) in qualified if task == task_id}
            if bare and not names_task and task_id in own:
                if len(own) == 1:
                    counted |= bare
                else:
                    ambiguous.add(key)
            for ac in counted:
                if ac in named:
                    named[ac].add(key)
    findings = []
    seen = set()
    for gate in contract['verification_plan']:
        if gate['gate'] == 'G2' and gate['check'] == 'tests':
            for ac in gate.get('args', []):
                if ac in seen or not _AC.fullmatch(ac):
                    continue
                seen.add(ac)
                if not named.get(ac):
                    findings.append(_finding('untested', ac, '%s is named by no test of %s under the naming rules'
                                             % (ac, task_id)))
    return {'named': {ac: sorted(named[ac]) for ac in acs}, 'ambiguous': sorted(ambiguous), 'findings': findings}


def listing_record(task_id, contract_version, findings, recorder, source_class):
    """The one blocking record for a contract version's findings, or None when there are none (TASK-022 AC5). It is
    returned, never written. Raises ValueError for an argument out of its form, an element of findings included: each
    is a dict with exactly the keys kind (one of KINDS), ref and detail (non-empty strings) (TASK-178 AC3)."""
    if not _full(_TASK, task_id):
        raise ValueError('task_id is not TASK- followed by three digits')
    if not _full(_VERSION, contract_version):
        raise ValueError('contract_version is not v followed by digits')
    if not _text(recorder):
        raise ValueError('recorder is not a non-empty string')
    if source_class not in SOURCE_CLASSES:
        raise ValueError('source_class is not deterministic_tool_local or deterministic_tool_external_ci')
    if not isinstance(findings, list):
        raise ValueError('findings is not a list')
    for found in findings:
        if not (isinstance(found, dict) and set(found) == {'kind', 'ref', 'detail'} and found['kind'] in KINDS
                and _text(found['ref']) and _text(found['detail'])):
            raise ValueError('an element of findings is not a finding')
    if not findings:
        return None
    record_id = hashlib.sha256('\n'.join(('ac-tests', task_id, contract_version)).encode('utf-8')).hexdigest()
    record = {'record_id': record_id, 'fact_kind': 'observation', 'source_class': source_class, 'recorder': recorder,
              'subject': task_id, 'evidence_type': 'ac_tests', 'outcome': 'blocking', 'blocking_kind': 'other'}
    if records.check_record(record):
        raise ValueError('the record is not in the form of specification 2 section 6.2')
    return record
