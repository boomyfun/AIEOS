"""TASK-352 and TASK-363: what SEC-001 and SEC-002 read and when they fail. These tests compare the workflow's text
only; what the steps do, the self-test of SEC-001 among it, is shown by scratch runs and by the CI, and by no test."""
import hashlib
import pathlib
import unittest

FLOW = pathlib.Path(__file__).resolve().parents[2] / '.github' / 'workflows' / 'aieos-checks.yml'
COLLECT = 'Collect the pushed commits and their changed paths'
SEC_001 = "SEC-001 secret scan (tip tree; every commit's message, file names and added lines)"
SEC_002 = "SEC-002 pattern rules (every commit's added lines)"

# SEC-001 is pinned whole, by the SHA-256 of the text after its name line.
SEC_001_SHA256 = 'aace64a46978944bf94a9f48069fda5c188e58db94cbd2086e08884b1257c90d'

# The lines of the collect step that SEC-001 rests on: the awk program that its self-test also runs, and the raw commit
# that it also counts.
COLLECT_LINES = [
    'printf \'%s\\n\' \'/^diff /{h=0; next} /^@@/{h=1; next} h && /^\\+/\' > ../added.awk',
    'git cat-file commit "$C" > "../c/$C.raw"',
]

# Every line of SEC-002, comments left out.
SCAN_002 = [
    'set -uo pipefail',
    'export LC_ALL=C',
    'count() {',
    'local a b r=0 bad=0',
    'a=$(grep -acE "$@" "$F") || r=$?',
    '[ "$r" -le 1 ] || bad=1',
    'b=$(tr -d \'\\000\' < "$F" | grep -acE "$@"; s=("${PIPESTATUS[@]}"); [ "${s[0]}" = 0 ] && [ "${s[1]}" -le 1 ]) |'
    '| bad=1',
    'if [ "${a:-0}" -ge "${b:-0}" ]; then echo "${a:-0}"; else echo "${b:-0}"; fi',
    'return "$bad"',
    '}',
    'H=0',
    'L=""',
    'BAD=0',
    'while read -r C; do',
    'F="../c/$C.added"',
    "e=$(count '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}') || BAD=1",
    "u=$(count -i 'github\\.com/') || BAD=1",
    'if [ $((e + u)) -gt 0 ]; then H=$((H + 1)); L="${L}${C:0:12} e-mail addresses $e, GitHub U'
    'RLs $u"$\'\\n\'; fi',
    'done < ../commits.txt',
    'echo "SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: $H"'
    ' | tee -a "$GITHUB_STEP_SUMMARY"',
    '[ -n "$L" ] && printf \'%s\' "$L" | tee -a "$GITHUB_STEP_SUMMARY"',
    'echo "SEC-002 not checked here: account names (DM A24 exemption) and the list of unrelated'
    ' projects; they stay with review" >> "$GITHUB_STEP_SUMMARY"',
    '[ "$H" = 0 ] && [ "$BAD" = 0 ]',
]


def body(name):
    """The text of the step after its name line."""
    text = FLOW.read_bytes().decode('utf-8')
    block = text[text.index('      - name: ' + name):]
    return block[:block.index('\n      - name: ', 1) + 1].partition('\n')[2]


def step(name):
    """The stripped lines of the step's run block, comments and empty lines left out."""
    block = body(name)
    rows = [row.strip() for row in block[block.index('        run: |'):].split('\n')[1:]]
    return [row for row in rows if row and not row.startswith('#')]


class SecretScanTest(unittest.TestCase):

    def test_the_secret_scan_is_this_text(self):
        """TASK-363 AC5: SEC-001 whole; the added readings, the byte pattern, the failures and the self-test stand in
        it."""
        self.assertEqual(hashlib.sha256(body(SEC_001).encode('utf-8')).hexdigest(), SEC_001_SHA256)

    def test_the_collect_step_gives_what_the_scan_reads(self):
        """TASK-363 AC5: the collect step writes the awk program and each raw commit."""
        lines = step(COLLECT)
        for line in COLLECT_LINES:
            self.assertEqual(lines.count(line), 1, line)

    def test_the_lines_of_the_pattern_rules_stand_in_order(self):
        """TASK-352 AC4 and TASK-363 AC5: every line of SEC-002, in order and with no other line."""
        self.assertEqual(step(SEC_002), SCAN_002)


if __name__ == '__main__':
    unittest.main()
