"""TASK-352: SEC-001 and SEC-002 also count text with its zero bytes removed, SEC-001 reads a commit's texts and
SEC-002 its added lines in the C locale. These tests compare the workflow's text only; what the steps do is shown by
scratch runs and by no test."""
import pathlib
import unittest

FLOW = pathlib.Path(__file__).resolve().parents[2] / '.github' / 'workflows' / 'aieos-checks.yml'
SEC_001 = "SEC-001 secret scan (tip tree; every commit's message, file names and added lines)"
SEC_002 = "SEC-002 pattern rules (every commit's added lines)"

# The lines of SEC-001 from its git grep line on, comments left out.
SCAN_001 = [
    'F=$(git grep -cE "$PAT" HEAD -- . || true)',
    'BAD=0',
    'R=0',
    "git grep -z -l -a -P '\\x00' HEAD -- . > ../zero.lst || R=$?",
    '[ "$R" -le 1 ] || BAD=1',
    "while IFS= read -r -d '' f; do",
    'git cat-file blob "$f" > ../blob.bin || BAD=1',
    'm=$(LC_ALL=C grep -acE "$PAT" ../blob.bin || true)',
    'n=$(tr -d \'\\000\' < ../blob.bin | LC_ALL=C grep -acE "$PAT" || true)',
    'if [ "${n:-0}" -lt "${m:-0}" ]; then n=$m; fi',
    'case $\'\\n\'"$F" in',
    '*$\'\\n\'"$f:"*) ;;',
    '*) if [ "${n:-0}" != 0 ]; then F="${F:+$F$\'\\n\'}$f:$n"; fi ;;',
    'esac',
    'done < ../zero.lst',
    'T=$(printf \'%s\\n\' "$F" | grep -c . || true)',
    'H=0',
    'L=""',
    'export LC_ALL=C',
    'count() {',
    'local a b',
    'a=$(grep -acE "$PAT" "$1" || true)',
    'b=$(tr -d \'\\000\' < "$1" | grep -acE "$PAT" || true)',
    'if [ "${a:-0}" -ge "${b:-0}" ]; then echo "${a:-0}"; else echo "${b:-0}"; fi',
    '}',
    'while read -r C; do',
    'm=$(count "../c/$C.msg")',
    'n=$(count "../c/$C.names")',
    'a=$(count "../c/$C.added")',
    'if [ $((m + n + a)) -gt 0 ]; then H=$((H + 1)); L="${L}${C:0:12} message lines $m, file na'
    'mes $n, added lines $a"$\'\\n\'; fi',
    'done < ../commits.txt',
    'echo "SEC-001 tip tree files with a secret pattern: $T; pushed commits with a hit: $H" | t'
    'ee -a "$GITHUB_STEP_SUMMARY"',
    '[ -n "$F" ] && printf \'%s\\n\' "$F" | sed -E \'s/^HEAD://\' | tee -a "$GITHUB_STEP_SUMMARY"',
    '[ -n "$L" ] && printf \'%s\' "$L" | tee -a "$GITHUB_STEP_SUMMARY"',
    '[ "$T" = 0 ] && [ "$H" = 0 ] && [ "$BAD" = 0 ]',
]

# Every line of SEC-002, comments left out.
SCAN_002 = [
    'set -uo pipefail',
    'export LC_ALL=C',
    'count() {',
    'local a b',
    'a=$(grep -acE "$@" "$F" || true)',
    'b=$(tr -d \'\\000\' < "$F" | grep -acE "$@" || true)',
    'if [ "${a:-0}" -ge "${b:-0}" ]; then echo "${a:-0}"; else echo "${b:-0}"; fi',
    '}',
    'H=0',
    'L=""',
    'while read -r C; do',
    'F="../c/$C.added"',
    "e=$(count '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}')",
    "u=$(count -i 'github\\.com/')",
    'if [ $((e + u)) -gt 0 ]; then H=$((H + 1)); L="${L}${C:0:12} e-mail addresses $e, GitHub U'
    'RLs $u"$\'\\n\'; fi',
    'done < ../commits.txt',
    'echo "SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: $H"'
    ' | tee -a "$GITHUB_STEP_SUMMARY"',
    '[ -n "$L" ] && printf \'%s\' "$L" | tee -a "$GITHUB_STEP_SUMMARY"',
    'echo "SEC-002 not checked here: account names (DM A24 exemption) and the list of unrelated'
    ' projects; they stay with review" >> "$GITHUB_STEP_SUMMARY"',
    '[ "$H" = 0 ]',
]


def step(name):
    """The stripped lines of the step's run block, comments and empty lines left out."""
    text = FLOW.read_bytes().decode('utf-8')
    block = text[text.index('      - name: ' + name):]
    block = block[:block.index('\n      - name: ', 1)]
    rows = [row.strip() for row in block[block.index('        run: |'):].split('\n')[1:]]
    return [row for row in rows if row and not row.startswith('#')]


class SecretScanTest(unittest.TestCase):

    def test_the_lines_of_the_secret_scan_stand_in_order(self):
        """TASK-352 AC4: every line of SEC-001 from the tip's git grep line on, in order and with no other line."""
        lines = step(SEC_001)
        self.assertEqual(lines[lines.index(SCAN_001[0]):], SCAN_001)

    def test_the_lines_of_the_pattern_rules_stand_in_order(self):
        """TASK-352 AC4: every line of SEC-002, in order and with no other line."""
        self.assertEqual(step(SEC_002), SCAN_002)


if __name__ == '__main__':
    unittest.main()
