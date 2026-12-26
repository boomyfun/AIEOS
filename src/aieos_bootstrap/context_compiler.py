"""The Context Compiler v1 (TASK-080): build_work_order(inputs) returns the Work Order of specification 6 revision 12,
sections 5 and 6, from values given.

This is a pure module, in resume_check.check's form: build_work_order reads no file, no clock and no environment,
starts no process, writes and appends nothing, mutates no input and never raises. It returns (work_order, None), or
(None, findings) with a non-empty list of strs and no partial Work Order. It imports only the standard library and
aieos_bootstrap.resume_check, of which it uses only meet and matches (specification 3's pattern rules); it never calls
resume_check.check, so layer 1 is not recomputed: it is taken from the Resume Check record that made the grant.

The inputs are a dict with exactly the keys task, session_id, base, contract, contract_hash, resume_record, articles,
components, interfaces, adrs, traced, files, derived_read_set, last_handoff and budgets, and may also hold intents
(task TASK-253; specification 6 revision 10: {intent id: {source_class, recorder, text}}, keyed exactly by the ids
INT-<digits> that the contract's objective names; absent, it is read as {}, so an objective that names an id is then
refused), and deferred_items (task TASK-267; specification 6 revision 11: a list of {id, title, resolve_in,
blocks_release, paths}, the open deferred items that the contract's write_set.paths touch, each path meeting one of
those patterns; absent, it is read as []), in the forms the task contract states; every value is JSON (a float finite,
every str encodable as UTF-8). The resume record must be CONTINUE or CONTINUE_WITH and name the same task, contract
hash and contract version; budgets are required: one int above 0 per layer, in bytes, with no default.

The Work Order has the keys task, contract_version, contract_hash, base, session_id, decision, contract, layers and
work_order_hash, the SHA-256 of the canonical form (UTF-8, keys sorted, no insignificant whitespace) of the object
without that key; it also has the key deferred_items, only when that list is not empty, and the hash covers it.
Its five layers, in the concept's order:
(1) constitution: the articles of the record's constitution.applicable;
(2) components: the components one of whose paths meets a write-set or read_set.paths pattern (a component path read
    as resume_check._folder reads it: itself and, with no wildcard, also "<it>/**"), and those a read_set.interfaces
    entry names, each with the interfaces that name it;
(3) traced: the traces_to entries, the acceptance criteria, the ADRs (adrs, keyed exactly by the ADR ids among the
    keys of input_state.intent_versions; with no such key, none), and one
    item "intent:<id>" per intent, its content the canonical form of {intent, source_class, recorder, text}, so that it
    reads as a recorded claim; an id named only outside the objective is not carried;
(4) files: the files a write-set or read_set.paths pattern matches, the files under a component a read_set.interfaces
    entry names, the file each read_set.schemas entry resolves to (exactly one, else findings), and the derived paths
    present in files;
(5) handoff: the last handoff, or no item.
An item is {ref, hash, content}, or {ref, hash} when given as a reference; items are ordered by ref. While a layer's
content bytes are over its budget, items become references: the largest content first, ties by ref. A reference keeps
the hash of the content it replaces; never a summary and never a shortened content.

Stated choices, each this task's choice (specification 6 section 11 stays open for its next revision): the order of
turning items into references; the item refs (an article's id, "component:<id>", a traces_to entry as written, an AC
id, "adr:<id>", "intent:<id>", a repository path, the handoff's own ref); the layer and item shapes; the findings form.
The field deferred_items is no layer and has no budget (task TASK-282, DEF-0201): it is carried whole, never turned
into references, so a Work Order that touches many open items can exceed the sum of the layer budgets; no bound is
set here; the launch refuses a Work Order over launcher.LAUNCH_WORK_ORDER_MAX characters (DEF-0142).

Limits: the inputs' truth is the caller's; this module checks their form and their ties, not that they are what the
base holds, and "the last" handoff is the caller's choice. Inputs nested more than MAX_DEPTH (200) deep, or holding
more than MAX_NODES (1,000,000) values in all, a shared value counted at each place it appears, each give one finding,
after which no further value is walked, so later values that are not JSON are not reported (a later key of an object
already being walked is still checked). No reader of the inputs and no MCP tool are in this module (S3b waits for M7,
as TASK-080 wrote it): base_inputs reads the inputs, and mcp_server calls build_work_order.
"""
import hashlib
import json
import math
import re

from aieos_bootstrap import resume_check

_ADR_ID = re.compile(r'ADR-[0-9]+')
INPUT_KEYS = frozenset({
    'task', 'session_id', 'base', 'contract', 'contract_hash', 'resume_record', 'articles', 'components',
    'interfaces', 'adrs', 'traced', 'files', 'derived_read_set', 'last_handoff', 'budgets'})
OPTIONAL_KEYS = frozenset({'intents', 'deferred_items'})
INTENT_KEYS = frozenset({'source_class', 'recorder', 'text'})
DEFERRED_KEYS = frozenset({'id', 'title', 'resolve_in', 'blocks_release', 'paths'})
LAYERS = ('constitution', 'components', 'traced', 'files', 'handoff')
DECISIONS = ('CONTINUE', 'CONTINUE_WITH')
READ_SET_KEYS = ('paths', 'interfaces', 'schemas')
CONSTITUTION_KEYS = frozenset({'applicable', 'violated', 'no_result'})
COMPONENT_KEYS = frozenset({'id', 'paths', 'tags'})
INTERFACE_KEYS = frozenset({'id', 'component'})
HANDOFF_KEYS = frozenset({'ref', 'text'})
# The depth beyond which a value is refused rather than walked (a cycle among the inputs ends here too).
MAX_DEPTH = 200
# The number of values walked, a shared value counted at each place, beyond which the inputs are refused; it bounds the
# walk and the copy of a value that refers to itself more than once or doubles at each level (review t80s-S1, D-2192).
MAX_NODES = 1000000

_TASK = re.compile(r'TASK-[0-9]+')
_SESSION = re.compile(r'[A-Za-z0-9._-]{1,128}')
_COMMIT = re.compile(r'[0-9a-f]{40}|[0-9a-f]{64}')
_HEX64 = re.compile(r'[0-9a-f]{64}')
_VERSION = re.compile(r'v[0-9]+')
_INTENT = re.compile(r'\bINT-[0-9]+\b')
_DEFERRED_ID = re.compile(r'DEF-[0-9]+')


def build_work_order(inputs):
    """The Work Order of the given inputs: (work_order, None), or (None, findings). Never raises."""
    try:
        return _build(inputs)
    except Exception as e:  # any failure is a finding, never an exception
        return None, ['the inputs could not be compiled: ' + type(e).__name__]


def _build(inputs):
    if not isinstance(inputs, dict):
        return None, ['inputs is not an object']
    findings = []
    _json_value(inputs, 'inputs', findings, 0)
    if findings:
        return None, findings
    missing = sorted(INPUT_KEYS - set(inputs))
    if missing:
        findings.append('inputs lacks ' + ', '.join(missing))
    extra = sorted(set(inputs) - INPUT_KEYS - OPTIONAL_KEYS)
    if extra:
        findings.append('inputs has keys this task does not name: ' + ', '.join(extra))
    if findings:
        return None, findings
    inp = json.loads(_dumps(inputs))
    inp.setdefault('intents', {})
    inp.setdefault('deferred_items', [])
    _check(inp, findings)
    if findings:
        return None, findings
    layers = _layers(inp, findings)
    if findings:
        return None, findings
    contract = inp['contract']
    work_order = {'task': inp['task'], 'contract_version': contract['contract_version'],
                  'contract_hash': inp['contract_hash'], 'base': inp['base'], 'session_id': inp['session_id'],
                  'decision': inp['resume_record']['decision'], 'contract': contract, 'layers': layers}
    if inp['deferred_items']:
        work_order['deferred_items'] = inp['deferred_items']
    work_order['work_order_hash'] = _sha256(_dumps(work_order))
    return work_order, None


# ---------------------------------------------------------------------------------------------------------------
# Value forms

def _dumps(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)


def _sha256(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def _utf8(text):
    try:
        text.encode('utf-8')
    except UnicodeEncodeError:
        return False
    return True


def _json_value(value, where, findings, depth, count=None):
    """Appends a finding for each part of value that is not JSON and is met before the walk stops: a float that is not
    finite, a str or key UTF-8 cannot encode, a key that is not a str, or any other type. The walk stops at the first
    nesting deeper than MAX_DEPTH, or when more than MAX_NODES values are visited: each gives one finding, after which
    no further value is walked, though a later key of an object already being walked is still checked (count holds the
    visits so far)."""
    if count is None:
        count = [0]
    if count[0] > MAX_NODES:
        return
    count[0] += 1
    if count[0] > MAX_NODES:
        findings.append('inputs hold more than %d values, a shared value counted at each place' % MAX_NODES)
    elif depth > MAX_DEPTH:
        findings.append('%s is nested more than %d deep' % (where, MAX_DEPTH))
        count[0] = MAX_NODES + 1  # one finding of this kind: nothing more is walked
    elif value is None or isinstance(value, (bool, int)):
        return
    elif isinstance(value, float):
        if not math.isfinite(value):
            findings.append(where + ' is a float that is not finite')
    elif isinstance(value, str):
        if not _utf8(value):
            findings.append(where + ' is a str UTF-8 cannot encode')
    elif isinstance(value, list):
        for i, x in enumerate(value):
            _json_value(x, '%s[%d]' % (where, i), findings, depth + 1, count)
    elif isinstance(value, dict):
        for k, x in value.items():
            if not isinstance(k, str):
                findings.append(where + ' has a key that is not a str')
            elif not _utf8(k):
                findings.append(where + ' has a key UTF-8 cannot encode')
            else:
                _json_value(x, where + '.' + k, findings, depth + 1, count)
    else:
        findings.append('%s is not a JSON value (%s)' % (where, type(value).__name__))


def _str(v):
    return isinstance(v, str) and v != ''


def _strs(v):
    return isinstance(v, list) and all(_str(x) for x in v)


def _text_map(v):
    return isinstance(v, dict) and all(_str(k) and isinstance(x, str) for k, x in v.items())


def _positive_int(v):
    return isinstance(v, int) and not isinstance(v, bool) and v > 0


def _need(findings, ok, what):
    if not ok:
        findings.append(what)


# ---------------------------------------------------------------------------------------------------------------
# The inputs (the task contract's header)

def _check(inp, findings):
    task = inp['task']
    _need(findings, isinstance(task, str) and _TASK.fullmatch(task) is not None, 'task is not TASK-<digits>')
    sid = inp['session_id']
    _need(findings, isinstance(sid, str) and _SESSION.fullmatch(sid) is not None,
          'session_id is not 1 to 128 of [A-Za-z0-9._-]')
    _need(findings, isinstance(inp['base'], str) and _COMMIT.fullmatch(inp['base']) is not None,
          'base is not 40 or 64 lowercase hex digits')
    _need(findings, isinstance(inp['contract_hash'], str) and _HEX64.fullmatch(inp['contract_hash']) is not None,
          'contract_hash is not 64 lowercase hex digits')
    _check_contract(inp, findings)
    if findings:
        return
    _check_record(inp, findings)
    if findings:
        return
    _check_sources(inp, findings)


def _check_contract(inp, findings):
    c = inp['contract']
    if not isinstance(c, dict):
        findings.append('contract is not an object')
        return
    _need(findings, c.get('task') == inp['task'], 'contract task differs from task')
    v = c.get('contract_version')
    _need(findings, isinstance(v, str) and _VERSION.fullmatch(v) is not None, 'contract contract_version is not v<digits>')
    _need(findings, _strs(c.get('traces_to')), 'contract traces_to is not a list of strs')
    ws = c.get('write_set')
    _need(findings, isinstance(ws, dict) and _strs(ws.get('paths')), 'contract write_set.paths is not a list of strs')
    rs = c.get('read_set')
    _need(findings, isinstance(rs, dict) and all(_strs(rs.get(k, [])) for k in READ_SET_KEYS),
          'contract read_set is not {paths, interfaces, schemas} of strs')
    acs = c.get('acceptance_criteria')
    _need(findings, isinstance(acs, list) and all(
        isinstance(a, dict) and len(a) == 1 and all(_str(k) and isinstance(t, str) for k, t in a.items()) for a in acs),
        'contract acceptance_criteria is not a list of one-entry maps from an AC id to its text')


def _check_record(inp, findings):
    r = inp['resume_record']
    if not isinstance(r, dict):
        findings.append('resume_record is not an object')
        return
    _need(findings, r.get('decision') in DECISIONS, 'resume_record decision is not CONTINUE or CONTINUE_WITH')
    _need(findings, r.get('subject') == inp['task'], 'resume_record subject differs from task')
    _need(findings, r.get('contract_hash') == inp['contract_hash'], 'resume_record contract_hash differs')
    _need(findings, r.get('contract_version') == inp['contract']['contract_version'],
          'resume_record contract_version differs from the contract')
    con = r.get('constitution')
    _need(findings, isinstance(con, dict) and set(con) == CONSTITUTION_KEYS and all(_strs(con[k]) for k in con),
          'resume_record constitution is not {applicable, violated, no_result} of article ids')


def _check_sources(inp, findings):
    contract = inp['contract']
    applicable = inp['resume_record']['constitution']['applicable']
    articles = inp['articles']
    _need(findings, _text_map(articles) and set(articles) == set(applicable),
          'articles is not {article id: text} keyed exactly by constitution.applicable')
    components = inp['components']
    comps_ok = isinstance(components, list) and all(
        isinstance(x, dict) and set(x) == COMPONENT_KEYS and _str(x['id']) and _strs(x['paths'])
        and _strs(x['tags']) for x in components)
    _need(findings, comps_ok, 'components is not a list of {id, paths, tags}')
    if comps_ok:
        ids = [x['id'] for x in components]
        _need(findings, len(ids) == len(set(ids)), 'a component id is given more than once')
    interfaces = inp['interfaces']
    ifaces_ok = isinstance(interfaces, list) and all(
        isinstance(i, dict) and set(i) == INTERFACE_KEYS and _str(i['id']) and _str(i['component']) for i in interfaces)
    _need(findings, ifaces_ok, 'interfaces is not a list of {id, component}')
    if ifaces_ok:
        ids = [i['id'] for i in interfaces]
        _need(findings, len(ids) == len(set(ids)), 'an interface id is given more than once')
        if comps_ok:
            known = {x['id'] for x in components}
            for i in interfaces:
                _need(findings, i['component'] in known, 'interface %s names no given component' % i['id'])
        for e in contract['read_set'].get('interfaces', []):
            _need(findings, e in ids, 'read_set.interfaces entry %s names no given interface' % e)
    traces = contract['traces_to']
    named_adrs = _adr_keys(contract)
    _need(findings, named_adrs is not None, 'contract: input_state.intent_versions is not a map')
    adrs = inp['adrs']
    _need(findings, _text_map(adrs) and set(adrs) == (named_adrs or set()),
          'adrs is not {ADR id: text} keyed exactly by the ADR ids of input_state.intent_versions')
    traced = inp['traced']
    _need(findings, _text_map(traced) and set(traced) == set(traces),
          'traced is not {entry: text} keyed exactly by the traces_to entries')
    objective = contract.get('objective')
    named = set(_INTENT.findall(objective)) if isinstance(objective, str) else set()
    intents = inp['intents']
    _need(findings, isinstance(intents, dict) and set(intents) == named and all(
        isinstance(v, dict) and set(v) == INTENT_KEYS and all(isinstance(x, str) for x in v.values())
        for v in intents.values()),
        'intents is not {intent id: {source_class, recorder, text}} keyed exactly by the ids the objective names')
    items = inp['deferred_items']
    items_ok = isinstance(items, list) and all(
        isinstance(x, dict) and set(x) == DEFERRED_KEYS and isinstance(x['id'], str)
        and _DEFERRED_ID.fullmatch(x['id']) is not None and _str(x['title']) and _str(x['resolve_in'])
        and isinstance(x['blocks_release'], bool) and _strs(x['paths']) and len(x['paths']) > 0
        and len(set(x['paths'])) == len(x['paths']) for x in items)
    _need(findings, items_ok, 'deferred_items is not a list of {id, title, resolve_in, blocks_release, paths}')
    if items_ok:
        ids = [x['id'] for x in items]
        _need(findings, len(ids) == len(set(ids)), 'a deferred item id is given more than once')
        patterns = contract['write_set']['paths']
        for x in items:
            for p in x['paths']:
                _need(findings, any(resume_check.matches(q, p) for q in patterns),
                      'deferred_items %s: the path %s meets no write_set.paths pattern' % (x['id'], p))
    _need(findings, _text_map(inp['files']), 'files is not {repository path: text}')
    _need(findings, _strs(inp['derived_read_set']), 'derived_read_set is not a list of repository paths')
    h = inp['last_handoff']
    _need(findings, h is None or (isinstance(h, dict) and set(h) == HANDOFF_KEYS and _str(h['ref'])
                                  and isinstance(h['text'], str)), 'last_handoff is not null or {ref, text}')
    b = inp['budgets']
    _need(findings, isinstance(b, dict) and set(b) == set(LAYERS) and all(_positive_int(v) for v in b.values()),
          'budgets is not {layer name: an int above 0} for the five layers')


def _adr_keys(contract):
    """The ADR ids among the keys of input_state.intent_versions; an empty set with no input_state or no
    intent_versions; None when input_state or intent_versions is no map."""
    state = contract.get('input_state')
    if state is None or (isinstance(state, dict) and 'intent_versions' not in state):
        return set()
    versions = state.get('intent_versions') if isinstance(state, dict) else None
    if not isinstance(versions, dict):
        return None
    return {k for k in versions if isinstance(k, str) and _ADR_ID.fullmatch(k)}


# ---------------------------------------------------------------------------------------------------------------
# The layers (specification 6 section 6)

def _folder(path):
    """A component path, read as resume_check._folder reads it: the path itself and, when it has no wildcard, the
    folder it may name (<it>/**). As patterns of resume_check, a path without "/" is met at any depth."""
    if '*' in path:
        return [path]
    return [path, path.rstrip('/') + '/**']


def _stem(path):
    """The last name of a path without its extension."""
    name = path.rsplit('/', 1)[-1]
    return name.rsplit('.', 1)[0] if '.' in name else name


def _layers(inp, findings):
    contract = inp['contract']
    rs = contract['read_set']
    declared = contract['write_set']['paths'] + rs.get('paths', [])
    components = inp['components']
    owner = {i['id']: i['component'] for i in inp['interfaces']}
    named = {owner[e] for e in rs.get('interfaces', [])}
    selected = [x for x in components if x['id'] in named
                or any(resume_check.meet(q, d) for p in x['paths'] for q in _folder(p) for d in declared)]
    named_paths = [q for x in components if x['id'] in named for p in x['paths'] for q in _folder(p)]
    selected_paths = [q for x in selected for p in x['paths'] for q in _folder(p)]
    files = inp['files']

    schema_files = set()
    for s in rs.get('schemas', []):
        found = sorted(p for p in files if _stem(p) == s and any(resume_check.matches(q, p) for q in selected_paths))
        if len(found) == 1:
            schema_files.add(found[0])
        else:
            findings.append('read_set.schemas entry %s resolves to %d files under the selected components, not one'
                            % (s, len(found)))
    if findings:
        return None

    derived = set(inp['derived_read_set'])
    chosen = [p for p in files if p in schema_files or p in derived
              or any(resume_check.matches(d, p) for d in declared)
              or any(resume_check.matches(q, p) for q in named_paths)]

    articles = inp['articles']
    traced = inp['traced']
    adrs = inp['adrs']
    handoff = inp['last_handoff']
    sources = [
        [(a, articles[a]) for a in inp['resume_record']['constitution']['applicable']],
        [('component:' + x['id'], _dumps({'component': x, 'interfaces': sorted(i for i, c in owner.items()
                                                                              if c == x['id'])}))
         for x in selected],
        [(t, traced[t]) for t in contract['traces_to']]
        + [(k, text) for a in contract['acceptance_criteria'] for k, text in a.items()]
        + [('adr:' + t, adrs[t]) for t in sorted(adrs)]
        + [('intent:' + i, _dumps(dict(v, intent=i))) for i, v in inp['intents'].items()],
        [(p, files[p]) for p in chosen],
        [(handoff['ref'], handoff['text'])] if handoff is not None else [],
    ]
    layers = []
    for n, (name, pairs) in enumerate(zip(LAYERS, sources), 1):
        refs = [r for r, _ in pairs]
        if len(refs) != len(set(refs)):
            findings.append('layer %d (%s) has a ref more than once' % (n, name))
        items = [{'ref': r, 'hash': _sha256(text), 'content': text} for r, text in sorted(pairs)]
        layers.append({'layer': n, 'name': name, 'items': _fit(items, inp['budgets'][name])})
    return layers


def _fit(items, budget):
    """Turns items into references, the largest content first, ties by ref, until the layer's content bytes are within
    its budget. A reference keeps its ref and hash; a content is never shortened."""
    size = {i['ref']: len(i['content'].encode('utf-8')) for i in items}
    total = sum(size.values())
    dropped = set()
    for ref in sorted(size, key=lambda r: (-size[r], r)):
        if total <= budget:
            break
        dropped.add(ref)
        total -= size[ref]
    return [{'ref': i['ref'], 'hash': i['hash']} if i['ref'] in dropped else i for i in items]
