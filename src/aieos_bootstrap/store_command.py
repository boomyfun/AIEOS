"""``aieos store``: the local store that every start needs, made in a project that has none (task TASK-388; DEF-0271;
specification 7 section 3). It imports the standard library (json, os) and this package's writer only.

``run(root, as_json, environ, open_store=None)`` returns (the exit code, the whole output). With any name of
RUNTIME_VARS in environ (an empty value counts) it gives exit 1 and RUNTIME_REFUSAL, nothing looked at. In a folder
without the project-state directory it gives exit 1 and NO_LAYOUT: a store made first would make that directory, and
aieos init refuses where it stands. Else it calls writer.open_store(root) once: that makes a store where none is, and
one that is there it checks and does not write to, though SQLite then takes back what a stopped process left half
written. Exit 0 says which of the two it was, and always that the folder stays
out of Git, with the line for the ignore file; nothing here writes that file or looks whether the line is there. Any
raise, a store that is damaged or of another form among them, gives exit 1 and "store: a step raised <type>"; nothing
is repaired or removed (DEF-0041 (j)). Under --json the output is one line with exactly created, findings and ignore,
or, with exit 1, with findings alone.

Limits: a store is of one machine: after a clone of the project it is made again, with a counter that begins at 0;
whether a store was there is looked at before the call, so of two runs at once both can say that they made it, or one
can be refused though a good store then stands; a first making that fails can leave the folder and an empty file, which
the next run refuses; a symbolic link in the place of the store or of a folder above it is followed (writer.py).
"""
import json
import os

from aieos_bootstrap import writer

RUNTIME_VARS = ('AIEOS_SESSION_ID', 'AIEOS_ROOT', 'AIEOS_BASE')
RUNTIME_REFUSAL = 'store: refused inside a runtime (it writes, as init does)'
NO_LAYOUT = 'store: the folder holds no %s; run init there first' % writer.STATE_DIR
IGNORE = '%s/%s/' % (writer.STATE_DIR, writer.LOCAL_DIR)


def _refused(finding, as_json):
    if as_json:
        return 1, json.dumps({'findings': [finding]}, sort_keys=True) + '\n'
    return 1, 'finding: %s\n' % finding


def run(root, as_json, environ, open_store=None):
    """(the exit code, the whole output); see the module docstring. It raises no Exception."""
    try:
        if any(name in environ for name in RUNTIME_VARS):
            return _refused(RUNTIME_REFUSAL, as_json)
        if not os.path.isdir(os.path.join(root, writer.STATE_DIR)):
            return _refused(NO_LAYOUT, as_json)
        there = os.path.exists(writer.store_path(root))
        (writer.open_store if open_store is None else open_store)(root)
    except Exception as exc:
        return _refused('store: a step raised %s' % type(exc).__name__, as_json)
    if as_json:
        return 0, json.dumps({'findings': [], 'created': not there, 'ignore': IGNORE}, sort_keys=True) + '\n'
    return 0, ('store: %s\nstore: it is for this machine alone; keep it out of Git with the line "%s" in the file '
               '.gitignore\n' % ('it was there already' if there else 'made', IGNORE))
