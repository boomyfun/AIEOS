"""Properties of listed_change_check.safe over generated texts (task TASK-258, AC5): it never raises, it returns a bool, and it returns False for any text
that adds an import to the base."""
import random
import unittest

from aieos_bootstrap import listed_change_check as lcc

BASE = '''import json
import re
from aieos_bootstrap import records

LIMIT = 3


def helper(x):
    return records.check_log(x)
'''
FRAGMENTS = (
    'X = 1', 'Y = (1, 2)', 'def f(a):\n    return a', 'def g():\n    return records.check_log(b"")',
    'def h(x):\n    return x.append(1)', 'class C:\n    pass', 'import os', 'from os import path',
    'def k():\n    import sys\n    return sys', 'X = helper(1)', 'def m(x):\n    return getattr(x, "a")',
    'def n():\n    return __import__("os")', 'x: int = 1', '@staticmethod\ndef p():\n    pass', 'if LIMIT:\n    Z = 1',
    'def q(x):\n    return x.write_text("")', 'def r():\n    records.SOME.clear()', '(', ')', 'def (:', '\x00', 'lambda: 0',
)
IMPORTS = ('import os', 'import sys', 'import json as j', 'import pickle', 'from os import path', 'from json import dumps',
           'import re, os', 'from . import x', 'import importlib', 'import builtins')


def texts(rng, n):
    for _ in range(n):
        parts = [rng.choice(FRAGMENTS) for _ in range(rng.randint(0, 4))]
        yield BASE + '\n\n' + '\n\n'.join(parts) + '\n'


class Properties(unittest.TestCase):
    def test_safe_never_raises_and_returns_a_bool_over_generated_texts(self):
        rng = random.Random(258)
        for new in texts(rng, 1500):
            result = lcc.safe(BASE, new)
            self.assertIs(type(result), bool)
        for base in texts(rng, 300):
            self.assertIs(type(lcc.safe(base, base)), bool)

    def test_an_added_import_always_gives_false(self):
        rng = random.Random(2580)
        for new in texts(rng, 600):
            for line in (rng.choice(IMPORTS), rng.choice(IMPORTS)):
                with_import = line + '\n' + new
                self.assertIs(lcc.safe(BASE, with_import), False, line)
                self.assertIs(lcc.safe(BASE, new + '\n' + line + '\n'), False, line)

    def test_unchanged_text_of_the_base_is_safe_and_arbitrary_other_types_are_not(self):
        self.assertIs(lcc.safe(BASE, BASE), True)
        rng = random.Random(25800)
        for value in (None, 0, 1.5, b'x', ['a'], ('a',), {'a': 1}, object(), BASE.encode()):
            self.assertIs(lcc.safe(value, BASE), False)
            self.assertIs(lcc.safe(BASE, value), False)
            self.assertIs(lcc.safe(value, value), False)
        self.assertIs(type(lcc.safe(BASE, rng.choice(FRAGMENTS))), bool)


if __name__ == '__main__':
    unittest.main()
