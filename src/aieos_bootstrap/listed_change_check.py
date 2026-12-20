"""The check of a change to a listed file (task TASK-258; plan A step 3, T-B; decisions D-9693, D-9694, D-9696, D-9697, D-9698).

``safe(base_text, new_text)`` decides, with ``ast`` only, whether the change of a listed file from base_text to new_text keeps the four promises of
D-9693 C3: no added or changed import; no assignment to, deletion of or setattr on an attribute of an imported module; no use of sys.modules, importlib,
builtins, exec or eval; no module-level code other than definitions and constants. It returns exactly True or False and never raises: a text that does
not parse, an argument that is not of exact type str, a recursion or memory error, and every form it cannot show safe give False. It imports only ast,
starts no process, reads no file, clock or environment and writes nothing. Nothing calls it yet.

Reading R1, the change. The two texts are parsed; a top-level statement that is equal by ast.dump in both texts is inherited (it was accepted under the
base's own rules): it is not judged again, and the inherited statements keep their relative order. Every new or changed top-level statement is judged in
full, nested nodes included, and a changed class is judged whole. The import statements of the new text, as a sequence, equal those of the base text, and
every import is one of the constants _ALLOWED_IMPORTS (a listed file whose base imports anything else is not open).

Reading R2, what a changed statement may hold. At top level only a docstring, a def, a class and an Assign of a Name to a constant (a Constant, or a tuple,
list, set or dict display of constants). No annotation anywhere, no decorator, no metaclass keyword, no global or nonlocal, no import in a function. A def's
defaults are constants. Every use of an imported module, as a call or as a value, is allowed only for a (module, name) pair of _PAIRS (calls) or
_VALUE_PAIRS (values); an ast node class is read only as the second argument of isinstance; a name bound by ``from pathlib import Path`` is only called, as
the pair (pathlib, Path); a deeper chain or a bare module name is refused. A method call is allowed only by a name of
_METHODS, on a receiver of which only the Name nodes are looked at: an import-bound name is allowed there only as the
callee of a call or as the name whose attribute is that callee (m.f(...)), so the receiver may be the result of a pair
call. Every dunder name or attribute, and every name of _FORBIDDEN, is refused. ``self`` and ``cls`` are
bound only as the first parameter of a method; an attribute store is allowed only on ``self``, a subscript store only on a name that no import binds.
A non-call attribute read is allowed only for a name of _ATTRS (a seed from the base texts) or for ``self.<name>`` where the class stores <name> on self;
an attribute chain therefore cannot reach a module through an object (such as a generator's frame). No Assign binds a name to an attribute rooted at an
imported module unless that attribute is the callee of a call or an ast node class of _AST_CLASSES that is the second argument of isinstance. The names help, license, credits, copyright, exit and quit, and the binding of isinstance, are refused. _BUILTINS is a fixed list.
unittest.main is not a pair, as the object it returns holds a module in .module. A value pair is seeded only for a value immutable through and through,
and a changed top-level statement that binds its name is refused unless it is an Assign of a tuple display of constants and of such tuple displays.

Reading R3, binding and removal. A name that a changed statement binds at module level (for a class, in the class body) may not be a name that the imports
bind, nor a name that an inherited statement reads unless the base already bound it at module level (so ``def Path`` before an inherited call of Path is
refused). A removed top-level name or class member may not be read by what remains, and may not be a builtin name.

Limits: the check is argued and tested, not proved complete. A local that holds an object returned by a whitelisted function could be changed in place by a
whitelisted method (for example update, pop or setdefault); a dunder inside a string constant is read-only text and is allowed; a string is not looked into.
The whitelists are constants of this module, seeded from the base texts of src/aieos_bootstrap/metrics_report.py and tests/unit/test_metrics_report.py; a
change of any of them is a change of machinery and is never auto-accepted. 'Immutable through and through' means a
constant of one of the types str, bytes, int, float, complex, bool, NoneType and Ellipsis, or a tuple or frozenset of
such values; the code enforces only the display of the rebinding (_frozen_tuple), and the seeded value itself is
checked by a test, not by safe(). The guard ``type(s) is ast.Assign`` of the rebinding rule is defence in depth:
without it a statement that binds a value pair's name and has no value field (a def, a class, a for) makes the check
raise, which safe() turns into False, and any other such statement that is not an Assign is refused by _frozen_tuple
or by module_stmt; so no test can tell it from its absence (an equivalent mutant)."""
import ast

_ALLOWED_IMPORTS = frozenset((('datetime', None), ('re', None), ('ast', None), ('json', None), ('unittest', None),
                              ('pathlib', 'Path'), ('aieos_bootstrap', 'records'), ('aieos_bootstrap', 'eventlog'),
                              ('aieos_bootstrap', 'metrics_report')))
_PAIRS = frozenset((('re', 'compile'), ('datetime', 'datetime'),
                    ('records', 'check_log'), ('eventlog', 'refusal_record'), ('metrics_report', 'report'),
                    ('json', 'dumps'), ('json', 'loads'), ('ast', 'parse'), ('ast', 'walk'), ('ast', 'get_docstring'),
                    ('unittest', 'TestCase'), ('pathlib', 'Path')))
_VALUE_PAIRS = frozenset((('metrics_report', 'METRIC_NAMES'),))
_AST_CLASSES = frozenset((('ast', 'Import'), ('ast', 'ImportFrom'), ('ast', 'Name'), ('ast', 'Attribute'), ('ast', 'Call'),
                          ('ast', 'Constant')))
_METHODS = frozenset(('add', 'append', 'assertEqual', 'assertFalse', 'assertIn', 'assertIsInstance', 'assertIsNone',
                      'assertNotEqual', 'assertNotIn', 'assertRaises', 'assertTrue', 'data', 'decode', 'encode', 'findings',
                      'fullmatch', 'get', 'group', 'items', 'join', 'ljust', 'pop', 'read_text', 'resolve', 'setdefault',
                      'split', 'startswith', 'total_seconds', 'update', 'values'))
# The attribute names that a non-call attribute read may use on any receiver that is not a seeded pair (D-9703 C1 point 1): the names of
# receiver kind "other" that a read-only run of attr_seed_258.py printed over the two base texts at d0253cf7 (D-9704 C3): 14 names. A name that
# reaches a frame, a module or the builtins (gi_frame, f_globals, f_builtins, parser, sys, modules and the like) is not in it and a test says so.
_ATTRS = frozenset(('args', 'attr', 'duplicate_of', 'event', 'func', 'id', 'keywords', 'lines', 'module', 'n', 'name', 'names', 'parents',
                    'value'))
_FORBIDDEN = frozenset(('getattr', 'setattr', 'delattr', 'vars', 'globals', 'locals', 'exec', 'eval', 'compile', 'open',
                        'input', 'breakpoint', 'type', 'memoryview', 'mock', 'patch', 'MagicMock', 'monkeypatch', 'help',
                        'license', 'credits', 'copyright', 'exit', 'quit'))
_NO_BIND = frozenset(('self', 'cls', 'isinstance'))
_BUILTINS = frozenset(('abs aiter all anext any ascii bin bool breakpoint bytearray bytes callable chr classmethod compile complex copyright credits delattr dict dir divmod enumerate eval exec exit filter float format frozenset getattr globals hasattr hash help hex id input int isinstance issubclass iter len license list locals map max memoryview min next object oct open ord pow print property quit range repr reversed round set setattr slice sorted staticmethod str sum super tuple type vars zip True False None ArithmeticError AssertionError AttributeError BaseException EOFError Exception ImportError IndexError KeyError LookupError MemoryError NameError NotImplementedError OSError OverflowError RecursionError RuntimeError StopIteration SyntaxError SystemError TypeError ValueError ZeroDivisionError').split())


class _No(Exception):
    pass


def _fail():
    raise _No()


def _dunder(name):
    return len(name) > 4 and name.startswith('__') and name.endswith('__')


def _type_params(node):
    """The type parameters of a def or class (Python 3.12 and later), else empty."""
    try:
        return node.type_params
    except AttributeError:
        return ()


def _binds(tree):
    """(modules, names) bound by the top-level imports, or None when an import is not an allowed one."""
    mods = {}
    names = {}
    for s in tree.body:
        if isinstance(s, ast.Import):
            for a in s.names:
                if a.asname is not None or (a.name, None) not in _ALLOWED_IMPORTS:
                    return None
                mods[a.name] = a.name
        elif isinstance(s, ast.ImportFrom):
            if s.level != 0 or s.module is None:
                return None
            for a in s.names:
                if a.asname is not None or (s.module, a.name) not in _ALLOWED_IMPORTS:
                    return None
                if s.module == 'aieos_bootstrap':
                    mods[a.name] = a.name
                else:
                    names[a.name] = (s.module, a.name)
    return mods, names


def _const_default(v):
    """A default value: a Constant, or a tuple of constant defaults (AC2 (c))."""
    return type(v) is ast.Constant or (type(v) is ast.Tuple and all(_const_default(e) for e in v.elts))


def _rooted(e, mods):
    """True when e is an attribute chain whose base is a Name bound to an imported module."""
    while type(e) is ast.Attribute:
        e = e.value
    return type(e) is ast.Name and e.id in mods


def _const_display(v):
    t = type(v)
    if t is ast.Constant:
        return True
    if t in (ast.Tuple, ast.List, ast.Set):
        return all(_const_display(e) for e in v.elts)
    if t is ast.Dict:
        return all(k is not None and _const_display(k) for k in v.keys) and all(_const_display(e) for e in v.values)
    return False


class _Judge:
    def __init__(self, mods, names):
        self.mods = mods
        self.names = names

    def local(self, name):
        if _dunder(name) or name in _FORBIDDEN or name in self.mods or name in self.names or name in _NO_BIND:
            _fail()

    def name_load(self, e):
        if _dunder(e.id) or e.id in _FORBIDDEN or e.id in self.mods or e.id in self.names:
            _fail()

    def target(self, tg, ctx):
        t = type(tg)
        if t is ast.Name:
            self.local(tg.id)
        elif t in (ast.Tuple, ast.List):
            for e in tg.elts:
                self.target(e, ctx)
        elif t is ast.Starred:
            self.target(tg.value, ctx)
        elif t is ast.Subscript:
            if type(tg.value) is not ast.Name:
                _fail()
            self.name_load(tg.value)
            self.expr(tg.slice, ctx)
        elif t is ast.Attribute:
            if not (ctx['self'] and type(tg.value) is ast.Name and tg.value.id == 'self') or _dunder(tg.attr) \
                    or tg.attr in _FORBIDDEN:
                _fail()
        else:
            _fail()

    def attribute(self, e, ctx, callee):
        if _dunder(e.attr):
            _fail()
        v = e.value
        if type(v) is ast.Name and v.id in self.mods:
            pair = (self.mods[v.id], e.attr)
            if pair not in (_PAIRS if callee else _VALUE_PAIRS):
                _fail()
            return
        if e.attr in _FORBIDDEN or (type(v) is ast.Name and v.id in self.names):
            _fail()
        if callee:
            if e.attr not in _METHODS or not self.receiver_ok(v):
                _fail()
        else:
            own = type(v) is ast.Name and v.id == 'self' and ctx['self'] and e.attr in ctx['attrs']
            if e.attr not in _ATTRS and not own:
                _fail()
        self.expr(v, ctx)

    def ast_class(self, x):
        return (type(x) is ast.Attribute and type(x.value) is ast.Name and x.value.id in self.mods
                and (self.mods[x.value.id], x.attr) in _AST_CLASSES)

    def isinstance_arg(self, a, ctx):
        if self.ast_class(a) or (type(a) is ast.Tuple and a.elts and all(self.ast_class(x) for x in a.elts)):
            return
        self.expr(a, ctx)

    def call(self, e, ctx):
        f = e.func
        if type(f) is ast.Name:
            if f.id == 'isinstance' and len(e.args) == 2 and not e.keywords:
                self.expr(e.args[0], ctx)
                self.isinstance_arg(e.args[1], ctx)
                return
            if f.id in self.names:
                if self.names[f.id] not in _PAIRS:
                    _fail()
            else:
                self.name_load(f)
        elif type(f) is ast.Attribute:
            self.attribute(f, ctx, True)
        else:
            _fail()
        for a in e.args:
            self.expr(a, ctx)
        for k in e.keywords:
            self.expr(k.value, ctx)

    def expr(self, e, ctx):
        t = type(e)
        if t is ast.Constant:
            return
        if t is ast.Name:
            self.name_load(e)
        elif t is ast.Attribute:
            self.attribute(e, ctx, False)
        elif t is ast.Call:
            self.call(e, ctx)
        elif t is ast.BinOp:
            self.expr(e.left, ctx)
            self.expr(e.right, ctx)
        elif t is ast.BoolOp:
            for x in e.values:
                self.expr(x, ctx)
        elif t is ast.UnaryOp:
            self.expr(e.operand, ctx)
        elif t is ast.Compare:
            self.expr(e.left, ctx)
            for x in e.comparators:
                self.expr(x, ctx)
        elif t is ast.IfExp:
            for x in (e.test, e.body, e.orelse):
                self.expr(x, ctx)
        elif t in (ast.Tuple, ast.List, ast.Set):
            for x in e.elts:
                self.expr(x, ctx)
        elif t is ast.Dict:
            for k in e.keys:
                if k is not None:
                    self.expr(k, ctx)
            for x in e.values:
                self.expr(x, ctx)
        elif t is ast.Subscript:
            self.expr(e.value, ctx)
            self.expr(e.slice, ctx)
        elif t is ast.Slice:
            for x in (e.lower, e.upper, e.step):
                if x is not None:
                    self.expr(x, ctx)
        elif t is ast.JoinedStr:
            for x in e.values:
                self.expr(x, ctx)
        elif t is ast.FormattedValue:
            self.expr(e.value, ctx)
            if e.format_spec is not None:
                self.expr(e.format_spec, ctx)
        elif t is ast.Starred:
            self.expr(e.value, ctx)
        elif t in (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp):
            for g in e.generators:
                if g.is_async:
                    _fail()
                self.target(g.target, ctx)
                self.expr(g.iter, ctx)
                for c in g.ifs:
                    self.expr(c, ctx)
            if t is ast.DictComp:
                self.expr(e.key, ctx)
                self.expr(e.value, ctx)
            else:
                self.expr(e.elt, ctx)
        elif t is ast.Lambda:
            a = e.args
            for x in a.posonlyargs + a.args + a.kwonlyargs + [y for y in (a.vararg, a.kwarg) if y is not None]:
                self.local(x.arg)
            for d in a.defaults + [d for d in a.kw_defaults if d is not None]:
                if not _const_default(d):
                    _fail()
            self.expr(e.body, ctx)
        else:
            _fail()

    def stmts(self, body, ctx):
        for s in body:
            self.stmt(s, ctx)

    def stmt(self, s, ctx):
        t = type(s)
        if t is ast.Expr:
            self.expr(s.value, ctx)
        elif t is ast.Assign:
            self.no_alias(s.value)
            for tg in s.targets:
                self.target(tg, ctx)
            self.expr(s.value, ctx)
        elif t is ast.AugAssign:
            self.no_alias(s.value)
            self.target(s.target, ctx)
            self.expr(s.value, ctx)
        elif t is ast.Return:
            if s.value is not None:
                self.expr(s.value, ctx)
        elif t in (ast.If, ast.While):
            self.expr(s.test, ctx)
            self.stmts(s.body, ctx)
            self.stmts(s.orelse, ctx)
        elif t is ast.For:
            self.target(s.target, ctx)
            self.expr(s.iter, ctx)
            self.stmts(s.body, ctx)
            self.stmts(s.orelse, ctx)
        elif t is ast.With:
            for it in s.items:
                self.expr(it.context_expr, ctx)
                if it.optional_vars is not None:
                    self.target(it.optional_vars, ctx)
            self.stmts(s.body, ctx)
        elif t is ast.Try:
            self.stmts(s.body, ctx)
            for h in s.handlers:
                if h.type is not None:
                    self.expr(h.type, ctx)
                if h.name is not None:
                    self.local(h.name)
                self.stmts(h.body, ctx)
            self.stmts(s.orelse, ctx)
            self.stmts(s.finalbody, ctx)
        elif t is ast.Raise:
            for x in (s.exc, s.cause):
                if x is not None:
                    self.expr(x, ctx)
        elif t is ast.Assert:
            self.expr(s.test, ctx)
            if s.msg is not None:
                self.expr(s.msg, ctx)
        elif t is ast.Delete:
            for tg in s.targets:
                self.target(tg, ctx)
        elif t in (ast.Pass, ast.Break, ast.Continue):
            pass
        elif t is ast.FunctionDef:
            self.local(s.name)
            self.funcdef(s, False)
        else:
            _fail()

    def no_alias(self, value):
        """AC2 (e): no Assign binds a name to an attribute rooted at an imported module unless it is the callee of a call or an ast class that is the 2nd argument of isinstance."""
        calls = [c for c in ast.walk(value) if type(c) is ast.Call]
        allowed = {id(c.func) for c in calls}
        for c in calls:
            if type(c.func) is ast.Name and c.func.id == 'isinstance' and len(c.args) == 2 and not c.keywords:
                arg = c.args[1]
                allowed.update(id(x) for x in (arg.elts if type(arg) is ast.Tuple else [arg]) if self.ast_class(x))
        for x in ast.walk(value):
            if type(x) is ast.Attribute and id(x) not in allowed and _rooted(x, self.mods):
                _fail()

    def receiver_ok(self, v):
        """Reading R2: the receiver of a method call holds no import-bound name except as the callee of a pair call."""
        callees = set()
        for c in ast.walk(v):
            if type(c) is ast.Call:
                f = c.func
                callees.add(id(f.value) if type(f) is ast.Attribute else id(f))
        return all(id(x) in callees for x in ast.walk(v)
                   if type(x) is ast.Name and (x.id in self.mods or x.id in self.names))

    def funcdef(self, node, in_class, attrs=frozenset()):
        a = node.args
        if node.decorator_list or node.returns is not None or _type_params(node):
            _fail()
        positional = a.posonlyargs + a.args
        every = positional + a.kwonlyargs + [y for y in (a.vararg, a.kwarg) if y is not None]
        for x in every:
            if x.annotation is not None:
                _fail()
        for x in every:
            if positional and x is positional[0] and in_class and x.arg in ('self', 'cls'):
                continue
            self.local(x.arg)
        for d in a.defaults + [d for d in a.kw_defaults if d is not None]:
            if not _const_default(d):
                _fail()
        first = positional[0].arg if positional else None
        self.stmts(node.body, {'self': in_class and first == 'self', 'attrs': attrs})

    def classdef(self, node):
        if node.decorator_list or node.keywords or _type_params(node):
            _fail()
        for b in node.bases:
            ok = type(b) is ast.Name and b.id in ('object', 'Exception')
            ok = ok or (type(b) is ast.Attribute and type(b.value) is ast.Name and self.mods.get(b.value.id) == 'unittest'
                        and b.attr == 'TestCase')
            if not ok:
                _fail()
        attrs = frozenset(x.attr for m in node.body if type(m) is ast.FunctionDef for x in ast.walk(m)
                          if type(x) is ast.Attribute and type(x.ctx) is ast.Store and type(x.value) is ast.Name
                          and x.value.id == 'self')
        for m in node.body:
            if type(m) is ast.Expr and type(m.value) is ast.Constant and type(m.value.value) is str:
                continue
            if type(m) is ast.FunctionDef:
                if m.name in self.mods or m.name in self.names:
                    _fail()
                self.funcdef(m, True, attrs)
            elif type(m) is ast.Assign and all(type(t) is ast.Name for t in m.targets) and _const_display(m.value):
                for t in m.targets:
                    self.local(t.id)
            else:
                _fail()

    def module_stmt(self, s):
        t = type(s)
        if t is ast.Expr and type(s.value) is ast.Constant and type(s.value.value) is str:
            return
        if t is ast.FunctionDef:
            self.local(s.name)
            self.funcdef(s, False)
        elif t is ast.ClassDef:
            self.local(s.name)
            self.classdef(s)
        elif t is ast.Assign and all(type(x) is ast.Name for x in s.targets) and _const_display(s.value):
            for x in s.targets:
                self.local(x.id)
        else:
            _fail()


def _bound(body):
    """The names that the top-level statements bind (a def or class name, or any Store name of another statement)."""
    out = set()
    for s in body:
        if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.add(s.name)
        else:
            out.update(n.id for n in ast.walk(s) if type(n) is ast.Name and type(n.ctx) is ast.Store)
    return out


def _members(cls):
    out = set()
    for m in cls.body:
        if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out.add(m.name)
        elif type(m) is ast.Assign:
            out.update(n.id for t in m.targets for n in ast.walk(t) if type(n) is ast.Name)
    return out


def _frozen_tuple(node):
    return type(node) is ast.Tuple and all(type(x) is ast.Constant or _frozen_tuple(x) for x in node.elts)


def _safe(base_text, new_text):
    b = ast.parse(base_text)
    n = ast.parse(new_text)
    bb = _binds(b)
    nb = _binds(n)
    if bb is None or nb is None or bb != nb:
        _fail()
    mods, names = nb
    imp = (ast.Import, ast.ImportFrom)
    if [ast.dump(s) for s in b.body if isinstance(s, imp)] != [ast.dump(s) for s in n.body if isinstance(s, imp)]:
        _fail()
    avail = {}
    for i, s in enumerate(b.body):
        avail.setdefault(ast.dump(s), []).append(i)
    last = -1
    inherited = []
    changed = []
    for s in n.body:
        slot = avail.get(ast.dump(s))
        if slot:
            i = slot.pop(0)
            if i < last:
                _fail()
            last = i
            inherited.append(s)
        else:
            changed.append(s)
    reads = {x.id for s in inherited for x in ast.walk(s) if type(x) is ast.Name}
    import_names = set(mods) | set(names)
    base_bound = _bound(b.body)
    judge = _Judge(mods, names)
    values = {name for _, name in _VALUE_PAIRS}
    for s in changed:
        if _bound([s]) & values and not (type(s) is ast.Assign and _frozen_tuple(s.value)):
            _fail()
        for name in _bound([s]):
            if name in import_names or (name in reads and name not in base_bound):
                _fail()
        judge.module_stmt(s)
    removed = base_bound - _bound(n.body)
    all_reads = {x.id for x in ast.walk(n) if type(x) is ast.Name}
    if removed & _BUILTINS or removed & all_reads:
        _fail()
    base_classes = {s.name: s for s in b.body if type(s) is ast.ClassDef}
    attrs = {x.attr for x in ast.walk(n) if type(x) is ast.Attribute}
    for s in n.body:
        if type(s) is ast.ClassDef and s.name in base_classes:
            gone = _members(base_classes[s.name]) - _members(s)
            if gone & all_reads or gone & attrs:
                _fail()
    return True


def safe(base_text, new_text):
    """True only when the change from base_text to new_text is shown safe under the readings above; False otherwise; never raises."""
    if type(base_text) is not str or type(new_text) is not str:
        return False
    try:
        return _safe(base_text, new_text) is True
    except Exception:
        return False
