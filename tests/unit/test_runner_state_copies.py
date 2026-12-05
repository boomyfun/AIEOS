"""Drift guard of the state helpers that conformance test modules each carry (DEF-0036; DEF-0046 F2).

The copies stay: the CI import rule refuses a module shared between test files and tests/ has no package file
(decision D-3599). This module fails when two copies of one name differ, when a listed module lacks its copy or
defines it twice, and when another test module of the unit, integration or property folders defines one of the names,
so a copy cannot drift silently. It reads the files as text and writes nothing."""
import ast
import pathlib
import unittest

TESTS = pathlib.Path(__file__).resolve().parents[1]
THREE = ('integration/test_governor_conformance.py', 'integration/test_runner_rc_run.py',
         'integration/test_runner_run.py')
FOUR = THREE + ('integration/test_runner_risk_run.py',)
SEVEN = FOUR + ('integration/test_runner_cb_run.py', 'property/test_runner_cb_properties.py',
                'unit/test_runner_cb.py')
COPIED = {
    'ADV_02_SHA256': SEVEN, 'CB_SET_SHA256': SEVEN, 'GOVERNOR_IDS': THREE, 'RC_STATE_IDS': THREE,
    'RISK_01_SHA256': FOUR, 'cb_record': SEVEN, 'cb_state': SEVEN, 'present_results': THREE, 'rc_state': THREE,
    'resume_check_record': THREE, 'risk_state': FOUR,
}


def definitions(text):
    """The module-level functions and single-name assignments of a source text, each name with the dumps of its
    definitions; line numbers do not enter a dump."""
    found = {}
    for node in ast.parse(text).body:
        if isinstance(node, ast.FunctionDef):
            name = node.name
        elif isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
        else:
            continue
        found.setdefault(name, []).append(ast.dump(node))
    return found


def differences(sources):
    """The drift findings over {folder/module file name: source text}; an empty list when every copy agrees."""
    out = []
    parsed = {module: definitions(text) for module, text in sources.items()}
    for name, modules in sorted(COPIED.items()):
        dumps = []
        for module in modules:
            got = parsed.get(module, {}).get(name, [])
            if len(got) != 1:
                out.append('%s: %s defines it %d times' % (name, module, len(got)))
            dumps.extend(got)
        if len(set(dumps)) > 1:
            out.append('%s: the copies differ' % name)
        for module, found in sorted(parsed.items()):
            if name in found and module not in modules:
                out.append('%s: %s also defines it' % (name, module))
    return out


def tree_sources():
    return {folder + '/' + p.name: p.read_text(encoding='utf-8')
            for folder in ('unit', 'integration', 'property')
            for p in sorted((TESTS / folder).glob('test_*.py'))}


class StateHelperCopiesTest(unittest.TestCase):
    def test_the_copies_agree(self):
        self.assertEqual(differences(tree_sources()), [])

    def test_a_changed_copy_is_found(self):
        for module in SEVEN:
            sources = tree_sources()
            changed = sources[module].replace("return 'null'", "return 'none'", 1)
            self.assertNotEqual(changed, sources[module], module)
            sources[module] = changed
            self.assertTrue([f for f in differences(sources) if f.endswith(': the copies differ')], module)

    def test_a_missing_and_an_extra_copy_are_found(self):
        sources = tree_sources()
        sources['integration/test_runner_risk_run.py'] = ''
        sources['unit/test_extra.py'] = 'def cb_record():\n    return []\n'
        found = differences(sources)
        self.assertIn('risk_state: integration/test_runner_risk_run.py defines it 0 times', found)
        self.assertIn('cb_record: unit/test_extra.py also defines it', found)


if __name__ == '__main__':
    unittest.main()
