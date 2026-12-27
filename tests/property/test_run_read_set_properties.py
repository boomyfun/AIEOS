"""Property tests of the read set that `aieos run` writes (task TASK-208, AC2; launcher._run_contract), standard
library only, with fixed seeds. For random lists of distinct trace entries in the form the argument step takes, and for
both kinds, the written contract, read by base_inputs' contract reader, holds a read set whose paths are those entries
in the order given and whose interfaces and schemas are empty, and the same entries as traces_to; with no entry the
read set's paths are empty. Each contract is also read by task_contract.parse_contract (TASK-360), which gives
no read set. Nothing is read from or written to a file and no process starts. Each test names its
criteria in its own docstring."""

import random
import string
import unittest

from aieos_bootstrap import base_inputs
from aieos_bootstrap import launcher
from aieos_bootstrap import task_contract

SEEDS = (1, 2, 3, 5, 8, 13, 21, 34)
ROUNDS = 25
HEAD = 'c' * 40
CHARS = string.ascii_letters + string.digits + '_.-'
WORDS = ('null', 'true', 'false', 'yes', 'no', 'on', 'off', '0', '1.5', '2026-12-04', 'docs', 'src', 'a')


def segment(rng):
    if rng.random() < 0.2:
        return rng.choice(WORDS)
    return ''.join(rng.choice(CHARS) for _ in range(rng.randint(1, 8)))


def entries(rng):
    found = []
    wanted = rng.randint(1, 6)
    while len(found) < wanted:
        path = '/'.join(segment(rng) for _ in range(rng.randint(1, 3)))
        if launcher._run_trace_ok(path) and path not in found:
            found.append(path)
    return found


def read_back(kind, paths):
    versions = tuple((p, 'a' * 64) for p in paths)
    write = ('docs/a.md',) if kind == 'single' else ()
    text = launcher._run_contract(kind, 'TASK-7', HEAD, 'INT-001', write, versions=versions)
    read = task_contract.parse_contract(text, 'TASK-7')
    found = (read['result'], read['findings'], read['task'], read['write_set'])
    wanted = base_inputs._parse_contract_text(text)
    assert found == ('read', [], 'TASK-7', wanted['write_set']['paths']), (kind, paths, found)
    return wanted


class TASK208ReadSet(unittest.TestCase):
    def test_the_read_set_is_the_traced_entries_in_order(self):
        """TASK-208 AC2: read set paths and traces_to are the traced entries in the order given, for both kinds."""
        for seed in SEEDS:
            rng = random.Random(seed)
            for _ in range(ROUNDS):
                paths = entries(rng)
                for kind in launcher.RUN_KINDS:
                    contract = read_back(kind, paths)
                    self.assertEqual(contract['read_set'], {'paths': paths, 'interfaces': [], 'schemas': []},
                                     (seed, kind, paths))
                    self.assertEqual(contract['traces_to'], paths, (seed, kind, paths))

    def test_without_a_trace_the_read_set_paths_are_empty(self):
        """TASK-208 AC2: with no traced entry the read set's paths are empty, for both kinds."""
        for kind in launcher.RUN_KINDS:
            contract = read_back(kind, [])
            self.assertEqual(contract['read_set'], {'paths': [], 'interfaces': [], 'schemas': []}, kind)
            self.assertEqual(contract['traces_to'], [], kind)


if __name__ == '__main__':
    unittest.main()
