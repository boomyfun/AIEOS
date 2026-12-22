"""Property tests of the Resume Check (TASK-008 AC14; INV-005's property_test): random well-formed inputs built in
memory with fixed seeds. Standard library only; nothing is read or written.
"""
import copy
import fnmatch
import random
import unittest

from aieos_bootstrap import records, resume_check as rc

SEEDS = (3, 11, 29, 47, 83)
RUNS = 60
RISKS = ('low', 'medium', 'high', 'critical')
FILES = ['src/app/core/a.py', 'src/app/api/b.py', 'src/app/util/c.py', 'docs/d.md', 'tests/e.py']
# The order of specification 3 section 7, written out here and not read from rc.ORDER (TASK-320, DEF-0035 R2 a): the
# first outcome that fired is the decision; CONTINUE is the decision when none fired.
SPEC_ORDER = ('STOP: violation', 'STOP: scope invalid', 'STOP: runtime insufficient', 'ESCALATE', 'BLOCKED', 'REPLAN',
              'CONTINUE_WITH')


def hexs(rng, n):
    return ''.join(rng.choice('0123456789abcdef') for _ in range(n))


def well_formed(rng):
    base, head = hexs(rng, 40), hexs(rng, 40)
    if rng.random() < 0.2:
        head = base
    deps = ['TASK-%d' % rng.randint(1, 9) for _ in range(rng.randint(0, 2))]
    budgets = {'retries': 2, 'tokens': '400k', 'wall_time': '2h', 'human_attention': '10m'}
    use = {'retries': {'used': rng.randint(0, 3), 'reported': rng.random() < 0.9},
           'tokens': {'used': rng.choice(['10k', '500k', '900k']), 'reported': rng.random() < 0.9},
           'wall_time': {'used': rng.choice(['10m', '3h']), 'reported': rng.random() < 0.9},
           'human_attention': {'used': '0m', 'reported': True}}
    return {
        'task_id': 'TASK-%d' % rng.randint(1, 999), 'log_seq': rng.randint(0, 50),
        'task_state': rng.choice(['READY', 'REWORK', 'IN_PROGRESS']),
        'contract': {'contract_version': 'v%d' % rng.randint(1, 3), 'task_type': 'implementation',
                     'risk': rng.choice(RISKS[:3]),
                     'input_state': {'base_commit': base, 'depends_on': deps, 'intent_versions': {'SPEC-003': 'v4'}},
                     'write_set': {'paths': [rng.choice(['src/app/core/**', 'src/app/core/a.py'])]},
                     'read_set': {'paths': [rng.choice(FILES)], 'interfaces': ['load_policy'], 'schemas': []},
                     'constitution': [], 'autonomy': {'budgets': budgets}},
        'contract_hash': 'a' * 64, 'approved_contract_hash': 'a' * 64, 'head_commit': head,
        'base_is_ancestor': rng.random() < 0.9,
        'commits': [{'id': hexs(rng, 40), 'paths': [{'path': p, 'change': rng.choice(['added', 'modified', 'deleted'])}
                                                    for p in rng.sample(FILES, rng.randint(0, 3))],
                     'submitted': rng.random() < 0.2} for _ in range(rng.randint(0, 2))],
        'components': [{'id': 'CMP-API', 'paths': ['src/app/api/**'], 'tags': []}],
        'interfaces': [{'id': 'load_policy', 'component': 'CMP-API'}],
        'symbols': [{'interface': 'load_policy', 'base': 'F', 'head': rng.choice(['F', 'G', None])}],
        'schemas': [], 'derived_read_set': [], 'observed_read_set': rng.choice([None, []]),
        'intent_current': {'SPEC-003': rng.choice(['v4', 'v4', 'v5', None])},
        'dependencies': {d: {'state': rng.choice(['DONE', 'DONE', 'STALE', 'READY', None]),
                             'stale_evidence': rng.random() < 0.3} for d in deps},
        'articles': [{'id': 'INV-001', 'scope': {'paths': ['src/**'], 'components': []}, 'applicability': None,
                      'violated': rng.choice([False, False, True, None])}],
        'runtime': {'adapter': 'an-adapter', 'max_risk': rng.choice(list(RISKS) + [None])},
        'risk_rules': [{'match': {'paths': ['src/**']}, 'risk': rng.choice(RISKS[:3])}],
        'policy_version': 'v2', 'budget_use': use,
    }


def cases():
    for seed in SEEDS:
        rng = random.Random(seed)
        for _ in range(RUNS):
            yield rng, well_formed(rng)


def reference_meet(a, b):
    """A small recursive form of meet for short patterns, written here: names from the root, "**" any number of names,
    "*" any part of one name, a pattern without "/" read as "**/" followed by it."""
    def parts(p):
        return p.split('/') if '/' in p else ['**', p]

    def names(x, y):
        if '*' not in x and '*' not in y:
            return x == y
        if '*' in x and '*' in y:
            return True
        return fnmatch.fnmatchcase(y, x) if '*' in x else fnmatch.fnmatchcase(x, y)

    def go(p, q):
        if not p and not q:
            return True
        if p and p[0] == '**':
            return go(p[1:], q) or bool(q) and go(p, q[1:])
        if q and q[0] == '**':
            return go(p, q[1:]) or bool(p) and go(p[1:], q)
        return bool(p) and bool(q) and names(p[0], q[0]) and go(p[1:], q[1:])
    return go(parts(a), parts(b))


class Meet(unittest.TestCase):
    """TASK-326 AC3: meet holds no recursive call and answers as the recursive form does."""

    def test_short_patterns_answer_as_the_recursive_reference(self):
        for seed in SEEDS:
            rng = random.Random(seed)
            for _ in range(1000):
                a, b = ('/'.join(rng.choice(['a', 'b', '*', 'a*', '**']) for _ in range(rng.randint(1, 4)))
                        for _ in range(2))
                self.assertEqual(rc.meet(a, b), reference_meet(a, b), (a, b))

    def test_thousands_of_parts_answer_without_an_error(self):
        deep = '/'.join(['a'] * 5000)
        self.assertTrue(rc.meet(deep, '**/a'))
        self.assertFalse(rc.meet(deep, '**/b'))
        self.assertTrue(rc.meet('a/**/a', deep))


class Properties(unittest.TestCase):
    def test_a_record_with_no_finding_and_one_value(self):
        for _, inp in cases():
            rec = rc.check(inp)
            self.assertEqual(records.check_decision('decision.execution', rec), [])
            self.assertTrue(rec['decision'] in records.EXECUTION_DECISIONS or ('error' in rec and rec['decision'] is None))
            for e in rec.get('state_effect', []):
                self.assertEqual(records.check_payload(e['type'], e['payload']), [])

    def test_the_same_inputs_give_the_same_record(self):
        for _, inp in cases():
            self.assertEqual(rc.check(inp), rc.check(copy.deepcopy(inp)))

    def test_the_decision_is_the_first_fired_in_order(self):
        for _, inp in cases():
            rec = rc.check(inp)
            fired = rec['outcomes_fired']
            self.assertEqual(fired, [o for o in SPEC_ORDER if o in fired])
            self.assertEqual(rec['decision'], fired[0] if fired else 'CONTINUE')

    def test_adding_a_fired_condition_never_gives_a_milder_decision(self):
        """TASK-320 (DEF-0035 R2 a): the rank is that of specification 3 section 7 written out in SPEC_ORDER (not
        rc.ORDER, so a reordering of the module is seen), and the mutations cover a condition of each check that a
        well-formed input can fire, one per check except check 1 (a base that is not an ancestor does fire ESCALATE, but it
        also leaves checks 2 and 3 not run, which can drop a STOP, so adding it is not monotone and the property cannot
        hold for it; its place is a second use of check 8, a tokens use over its limit): a commit, put first so that a later
        commit's change of the same path stays, that meets the write-set (2), a commit that meets the interface's
        component with a symbol that changed (3), the current intent gone (4), a dependency not DONE (5), an article
        violated (6), the runtime's max_risk gone (7) and the retries use over its limit (8)."""
        self.assertEqual(rc.ORDER, SPEC_ORDER)
        rank = {d: i for i, d in enumerate(SPEC_ORDER + ('CONTINUE',))}
        for rng, inp in cases():
            before = rc.check(inp)['decision']
            worse = copy.deepcopy(inp)
            choice = rng.randrange(8)
            if choice == 0:
                # check 1 is left out: a base that is not an ancestor fires ESCALATE and also makes the delta not
                # computable, so checks 2 and 3 are not run and a STOP can drop; that is not monotone, so the mutation
                # here is a second one of check 8
                worse['budget_use']['tokens'] = {'used': '900k', 'reported': True}
            elif choice == 1:
                worse['commits'].insert(0, {'id': hexs(rng, 40), 'paths': [{'path': 'src/app/core/a.py',
                                                                            'change': 'modified'}], 'submitted': False})
            elif choice == 2:
                worse['commits'].insert(0, {'id': hexs(rng, 40), 'paths': [{'path': 'src/app/api/b.py',
                                                                            'change': 'modified'}], 'submitted': False})
                worse['symbols'] = [{'interface': 'load_policy', 'base': 'F', 'head': 'G'}]
            elif choice == 3:
                worse['intent_current'] = {}
            elif choice == 4:
                worse['dependencies'] = {d: {'state': 'READY', 'stale_evidence': True} for d in worse['dependencies']}
            elif choice == 5:
                worse['articles'][0]['violated'] = True
            elif choice == 6:
                worse['runtime']['max_risk'] = None
            else:
                worse['budget_use']['retries'] = {'used': 9, 'reported': True}
            after = rc.check(worse)['decision']
            self.assertLessEqual(rank[after], rank[before], (choice, before, after))

    def test_the_inputs_are_never_changed(self):
        for _, inp in cases():
            before = copy.deepcopy(inp)
            rc.check(inp)
            self.assertEqual(inp, before)


if __name__ == '__main__':
    unittest.main()
