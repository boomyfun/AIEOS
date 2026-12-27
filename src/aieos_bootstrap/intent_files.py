"""The reader of intent files by their ids (specification 2 section 10a; tasks TASK-356 and TASK-358).

An id names one file of the project-state directory: REQ-<digits> intent/requirements/<id>.md, SPEC-<digits> or
SPEC-<digits>.<digits> intent/specs/<id>.md, ADR-<digits> intent/decisions/<id>.md. A traces_to entry or an
intent_versions key of one of these forms is an id; any other is not read here: it is a path, or, as a traces_to entry,
a finding (below).

read(contract, read_text) returns (traced, adrs, findings). traced is {id: text} for the requirement and specification
ids of traces_to, adrs is {id: text} for the ADR ids among the keys of input_state.intent_versions. With any finding
both maps are empty. The module opens no file and starts no process: every text is given by its caller, or comes from
a reader the caller passes, which reads at the commit the caller names. The function that read(contract, read_text) is
given gives the text of a file and raises for a file it cannot give; that exception is not caught here. A requirement
named only by a traced specification is read and checked and is in neither map. A traces_to entry that is a path into
the intent folder (names_an_intent_file) is a finding, for such a file is named by its id alone, and so is an entry that
is an id written another way (is_an_id_written_another_way).

version_of(ident, text, read_text) is for a reader that wants the version alone: (version, None), or (None, one
finding). Its read_text(path) gives (text, None), or (None, why) for a file it cannot give; each requirement that a
specification names is read through it and checked. A text that is no str is one finding.

profiles_of(ident, read_text) is for the evaluation: for a requirement or specification id it gives the evidence
profile of each requirement counted that has one, (list, None), or (None, one finding). Its read_text is that of
version_of. An exception that read_text raises is not caught by version_of or profiles_of.

The front matter is the lines between two "---" lines, the first being the file's first line. Each is "key: value";
traces_to is a list in square brackets on its line; evidence_profile is the key alone, followed by one line for each
dimension: two spaces, the dimension, ": " and the evidence types as a list in square brackets.
"""
import re

from aieos_bootstrap import writer

_FORMS = (
    (re.compile(r'REQ-[0-9]+'), 'requirement', 'requirements'),
    (re.compile(r'SPEC-[0-9]+(?:\.[0-9]+)?'), 'specification', 'specs'),
    (re.compile(r'ADR-[0-9]+'), 'adr', 'decisions'),
)
_KEYS = {
    'requirement': ('id', 'version', 'title', 'evidence_profile'),
    'specification': ('id', 'version', 'title', 'traces_to'),
    'adr': ('id', 'version', 'title'),
}
_VERSION = re.compile(r'v[0-9]+')
_LINE = re.compile(r'([a-z_]+):(?: (\S(?:.*\S)?))?')
_DIMENSION = re.compile(r'  ([a-z][a-z_]*): (\S(?:.*\S)?)')
_ITEM = re.compile(r'[^\s,\[\]](?:[^,\[\]]*[^\s,\[\]])?')


class _Refused(Exception):
    """One finding."""


def kind_of(ident):
    """'requirement', 'specification', 'adr', or None for a text that is no id."""
    for form, kind, _ in _FORMS:
        if isinstance(ident, str) and form.fullmatch(ident):
            return kind
    return None


def path_of(ident):
    """The repository path of the file an id names, or None."""
    for form, _, folder in _FORMS:
        if isinstance(ident, str) and form.fullmatch(ident):
            return '/'.join((writer.STATE_DIR, 'intent', folder, ident + '.md'))
    return None


def _plain_path(entry):
    """The entry cut at its first "#", a backslash read as a slash, without spaces at its ends."""
    return entry.split('#', 1)[0].replace('\\', '/').strip()


def names_an_intent_file(entry):
    """True for a traces_to entry that is a path into the intent folder, the folder itself or anything under it. The
    entry is cut at its first "#", a backslash is read as a slash, spaces at its ends are left out, "." and ".." are
    resolved (a ".." above the start is dropped) and letter case does not count. An entry that begins with a slash or a
    drive letter is an absolute path, and it is one into the folder where the state directory followed by "intent"
    stands anywhere in it."""
    if not isinstance(entry, str):
        return False
    text = _plain_path(entry)
    drive = re.match(r'[A-Za-z]:', text)
    if drive:
        text = text[2:]
    absolute = drive is not None or _plain_path(entry).startswith('/')
    names = []
    for name in text.split('/'):
        if name == '..':
            del names[-1:]
        elif name not in ('', '.'):
            names.append(name.lower())
    pair = [writer.STATE_DIR.lower(), 'intent']
    return any(names[k:k + 2] == pair for k in range(len(names) if absolute else 1))


def is_an_id_written_another_way(entry):
    """True for a traces_to entry that is no id and is one when it is cut at its first "#", "./" before it, ".md" at
    its end and the spaces around them are left out and its letters are read as capitals; a backslash is read as a
    slash."""
    if not isinstance(entry, str) or kind_of(entry) is not None:
        return False
    text = _plain_path(entry)
    while text.startswith('./'):
        text = text[2:].strip()
    text = text.upper()
    if text.endswith('.MD'):
        text = text[:-3].strip()
    return kind_of(text) is not None


def _list(value, where):
    """The items of "[a, b]": distinct, none empty; "[]" gives []."""
    if not (value.startswith('[') and value.endswith(']')):
        raise _Refused('%s is not a list in square brackets' % where)
    inner = value[1:-1]
    if inner == '':
        return []
    items = inner.split(', ')
    if not all(_ITEM.fullmatch(x) for x in items):
        raise _Refused('%s holds an item out of form' % where)
    if len(set(items)) != len(items):
        raise _Refused('%s holds an item twice' % where)
    return items


def parse(text, ident):
    """The front matter of the file an id names, as a dict, or _Refused with one finding."""
    kind = kind_of(ident)
    path = path_of(ident)
    if not isinstance(text, str):
        raise _Refused('%s: no text' % path)
    lines = text.split('\n')
    if lines[0] != '---' or '---' not in lines[1:]:
        raise _Refused('%s: no front-matter block between two "---" lines' % path)
    out = {}
    block = lines[1:1 + lines[1:].index('---')]
    profile = None
    for number, line in enumerate(block, 2):
        where = '%s: line %d' % (path, number)
        if profile is not None and line.startswith('  '):
            m = _DIMENSION.fullmatch(line)
            if m is None:
                raise _Refused('%s is not "  <dimension>: [<types>]"' % where)
            if m.group(1) in profile:
                raise _Refused('%s: a dimension twice' % where)
            types = _list(m.group(2), where)
            if not types:
                raise _Refused('%s: no evidence type' % where)
            profile[m.group(1)] = types
            continue
        m = _LINE.fullmatch(line)
        if m is None:
            raise _Refused('%s is not "key: value"' % where)
        key, value = m.group(1), m.group(2)
        profile = None
        if key not in _KEYS[kind]:
            raise _Refused('%s: a key that a %s does not have' % (where, kind))
        if key in out:
            raise _Refused('%s: a key twice' % where)
        if key == 'evidence_profile':
            if value is not None:
                raise _Refused('%s: evidence_profile takes its dimensions on the lines below' % where)
            profile = out[key] = {}
            continue
        if value is None:
            raise _Refused('%s: no value' % where)
        out[key] = _list(value, where) if key == 'traces_to' else value
    for key in ('id', 'version', 'title'):
        if key not in out:
            raise _Refused('%s: no %s' % (path, key))
    if out['id'] != ident:
        raise _Refused('%s: its id is not %s' % (path, ident))
    if not _VERSION.fullmatch(out['version']):
        raise _Refused('%s: its version is not "v" and digits' % path)
    if 'evidence_profile' in out and not out['evidence_profile']:
        raise _Refused('%s: an empty evidence_profile' % path)
    if kind == 'specification':
        if 'traces_to' not in out:
            raise _Refused('%s: no traces_to' % path)
        if not all(kind_of(x) == 'requirement' for x in out['traces_to']):
            raise _Refused('%s: its traces_to names what is no requirement id' % path)
    return out


def version_of(ident, text, read_text):
    """The version in the front matter of the file an id names: (version, None), or (None, one finding). A
    specification's version is given only when each requirement it names can be read through read_text and is not
    refused (specification 2 section 10a). The finding for a named requirement ends ")", so that a specification that
    is there is never taken for a missing file. A finding, never an exception, is what a text that is no id gives."""
    if kind_of(ident) is None:
        return None, 'contract: %r is no id' % (ident,)
    try:
        meta = parse(text, ident)
    except _Refused as refused:
        return None, str(refused)
    for requirement in meta.get('traces_to', ()):
        named, why = read_text(path_of(requirement))
        if why is None:
            try:
                parse(named, requirement)
                continue
            except _Refused as refused:
                why = str(refused)
        return None, '%s: a requirement it names cannot be read or is refused (%s)' % (path_of(ident), why)
    return meta['version'], None


def _file(ident, read_text):
    """The front matter of the file an id names, read through the read_text of version_of."""
    text, why = read_text(path_of(ident))
    if why is not None:
        raise _Refused(why)
    return parse(text, ident)


def profiles_of(ident, read_text):
    """The evidence profiles that a traced requirement or specification id brings: (list, None), or (None, one
    finding). The list holds one (requirement id, add) for each requirement counted that has an evidence_profile, add
    holding one {dimension, evidence_types} for each dimension in sorted order. The requirement counted is that of the
    id's own file, or for a specification each requirement that it names. Another kind of id, a file that read_text
    cannot give and a file that a rule of specification 2 section 10a refuses each give the finding."""
    if kind_of(ident) not in ('requirement', 'specification'):
        return None, 'contract: %r is no requirement or specification id' % (ident,)
    try:
        meta = _file(ident, read_text)
        counted = [(ident, meta)]
        if kind_of(ident) == 'specification':
            counted = [(x, _file(x, read_text)) for x in meta['traces_to']]
    except _Refused as refused:
        return None, str(refused)
    return [(x, [{'dimension': d, 'evidence_types': list(found['evidence_profile'][d])}
                 for d in sorted(found['evidence_profile'])])
            for x, found in counted if 'evidence_profile' in found], None


def _versions(contract):
    """The id keys of input_state.intent_versions with their values; {} where there is none."""
    state = contract.get('input_state')
    if state is None or (isinstance(state, dict) and 'intent_versions' not in state):
        return {}
    versions = state.get('intent_versions') if isinstance(state, dict) else None
    if not isinstance(versions, dict):
        raise _Refused('contract: input_state.intent_versions is not a map')
    return {k: v for k, v in versions.items() if kind_of(k) is not None}


def read(contract, read_text):
    """(traced, adrs, findings), as the module docstring states."""
    try:
        versions = _versions(contract)
        metas = {}

        def one(ident):
            text = read_text(path_of(ident))
            meta = parse(text, ident)
            if ident in versions and versions[ident] != meta['version']:
                raise _Refused('%s: intent_versions names another version than the file has' % path_of(ident))
            metas[ident] = meta
            return text

        traced, named = {}, set()
        for entry in contract['traces_to']:
            kind = kind_of(entry)
            if names_an_intent_file(entry):
                raise _Refused('contract: traces_to names a file of the intent folder by its path: %s' % entry)
            if is_an_id_written_another_way(entry):
                raise _Refused('contract: traces_to holds an id written another way: %s' % entry)
            if kind == 'adr':
                raise _Refused('contract: traces_to holds the ADR id %s' % entry)
            if kind is None:
                continue
            traced[entry] = one(entry)
        for entry in list(traced):
            for requirement in metas[entry].get('traces_to', ()):
                named.add(requirement)
                if requirement not in metas:
                    one(requirement)
        adrs = {}
        for ident in sorted(versions):
            if kind_of(ident) == 'adr':
                adrs[ident] = one(ident)
            elif ident not in traced and ident not in named:
                raise _Refused('contract: intent_versions names %s, which nothing traces' % ident)
        return traced, adrs, []
    except _Refused as refused:
        return {}, {}, [str(refused)]
