"""TASK-356: properties of intent_files over generated front matter and contracts (specification 2 section 10a)."""
import random
import unittest

from aieos_bootstrap import intent_files

RUNS = 300
ALPHABET = 'aZ09 -_.:[],#/\n\t\r\'"'


def noise(rng, n=24):
    return ''.join(rng.choice(ALPHABET) for _ in range(rng.randint(0, n)))


def file_of(ident, version='v1', extra=''):
    return '---\nid: %s\nversion: %s\ntitle: T\n%s---\nbody\n' % (ident, version, extra)


class Properties(unittest.TestCase):
    def test_a_damaged_file_is_refused_or_keeps_the_id_and_a_version_form(self):
        rng = random.Random(355)
        good = file_of('REQ-1', extra='evidence_profile:\n  security: [a, b]\n')
        read = refused = 0
        for _ in range(RUNS * 4):
            at = rng.randrange(len(good))
            text = good[:at] + noise(rng, 3) + good[at + rng.randint(0, 3):]
            try:
                meta = intent_files.parse(text, 'REQ-1')
            except intent_files._Refused:
                refused += 1
                continue
            read += 1
            self.assertEqual(meta['id'], 'REQ-1', repr(text))
            self.assertRegex(meta['version'], r'\Av[0-9]+\Z', repr(text))
            for types in meta.get('evidence_profile', {'x': ['y']}).values():
                self.assertTrue(types and len(types) == len(set(types)) and all(types), repr(text))
        self.assertGreater(read, 0)
        self.assertGreater(refused, 0)

    def test_any_text_is_read_or_refused_and_never_raises_otherwise(self):
        rng = random.Random(356)
        for _ in range(RUNS):
            for text in (noise(rng, 80), '---\n' + noise(rng, 80) + '\n---\n'):
                for ident in ('REQ-1', 'SPEC-1.1', 'ADR-1'):
                    try:
                        intent_files.parse(text, ident)
                    except intent_files._Refused:
                        pass

    def test_version_of_gives_exactly_one_of_a_version_and_a_finding(self):
        """TASK-357 AC5: over damaged files version_of raises nothing and gives a version or a finding, never both."""
        rng = random.Random(358)
        good = file_of('ADR-1')
        outcomes = set()
        for _ in range(RUNS * 2):
            at = rng.randrange(len(good))
            text = good[:at] + noise(rng, 3) + good[at + rng.randint(0, 3):]
            version, finding = intent_files.version_of('ADR-1', text, lambda path: (None, path + ' is missing'))
            self.assertNotEqual(version is None, finding is None, repr(text))
            outcomes.add(version is None)
            if finding is not None:
                self.assertFalse(finding.endswith(' is missing'), repr(text))
        self.assertEqual(outcomes, {True, False})

    def test_profiles_of_gives_exactly_one_of_a_list_and_a_finding(self):
        """TASK-358 AC4: over damaged files profiles_of raises nothing and gives a list or a finding, never both."""
        rng = random.Random(359)
        good = file_of('REQ-1', extra='evidence_profile:\n  security: [a, b]\n')
        outcomes = set()
        for _ in range(RUNS * 2):
            at = rng.randrange(len(good))
            text = good[:at] + noise(rng, 3) + good[at + rng.randint(0, 3):]
            found, finding = intent_files.profiles_of('REQ-1', lambda path: (text, None))
            self.assertNotEqual(found is None, finding is None, repr(text))
            outcomes.add(found is None)
        self.assertEqual(outcomes, {True, False})

    def test_a_read_is_all_or_nothing_and_opens_only_the_places_of_ids(self):
        rng = random.Random(357)
        pool = ['REQ-1', 'REQ-2', 'SPEC-1', 'SPEC-2.1', 'ADR-1', 'docs/a.md', 'x#1', 'REQ-x']
        outcomes = set()
        for _ in range(RUNS):
            traces = rng.sample(pool, rng.randint(0, 4))
            versions = {k: rng.choice(('v1', 'v2')) for k in rng.sample(pool, rng.randint(0, 3))}
            opened = []

            def read_text(path):
                opened.append(path)
                ident = path.rsplit('/', 1)[1][:-3]
                extra = 'traces_to: [REQ-2]\n' if ident.startswith('SPEC') else ''
                return file_of(ident, extra=extra)

            contract = {'traces_to': traces, 'input_state': {'intent_versions': versions}}
            traced, adrs, findings = intent_files.read(contract, read_text)
            places = {intent_files.path_of(x) for x in pool + ['REQ-2'] if intent_files.kind_of(x)}
            self.assertLessEqual(set(opened), places)
            if findings:
                outcomes.add('refused')
                self.assertEqual((traced, adrs), ({}, {}))
            else:
                outcomes.add('read')
                self.assertEqual(set(traced), {t for t in traces if intent_files.kind_of(t)})
                self.assertEqual(set(adrs), {k for k in versions if intent_files.kind_of(k) == 'adr'})
                for key, value in versions.items():
                    if intent_files.kind_of(key):
                        self.assertEqual(value, 'v1')
        self.assertEqual(outcomes, {'read', 'refused'})


if __name__ == '__main__':
    unittest.main()
