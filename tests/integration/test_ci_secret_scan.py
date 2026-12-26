"""TASK-352: SEC-001 and SEC-002 also count text with its zero bytes removed, and SEC-001 reads a commit's texts in the C
locale. These tests compare the workflow's text only; what the steps do is shown by scratch runs and by no test."""
import pathlib
import unittest

FLOW = pathlib.Path(__file__).resolve().parents[2] / '.github' / 'workflows' / 'aieos-checks.yml'
SEC_001 = "SEC-001 secret scan (tip tree; every commit's message, file names and added lines)"
SEC_002 = "SEC-002 pattern rules (every commit's added lines)"


def step(name):
    """The stripped lines of the step's run block."""
    text = FLOW.read_bytes().decode('utf-8')
    block = text[text.index('      - name: ' + name):]
    block = block[:block.index('\n      - name: ', 1)]
    return [row.strip() for row in block[block.index('        run: |'):].split('\n')[1:]]


class SecretScanTest(unittest.TestCase):

    def test_the_tip_scan_reads_the_blobs_with_zero_bytes_again(self):
        """TASK-352 AC1: the blobs of the tip that hold a zero byte are counted without those bytes."""
        lines = step(SEC_001)
        rest = lines[lines.index('F=$(git grep -cE "$PAT" HEAD -- . || true)'):]
        listing = ['R=0', 'git grep -z -l -a -P \'\\x00\' HEAD -- . > ../zero.lst || R=$?', '[ "$R" -le 1 ] || BAD=1']
        at = rest.index('R=0')
        self.assertEqual(rest[at:at + 3], listing)
        for wanted in ('git cat-file blob "$f" > ../blob.bin || BAD=1',
                       'm=$(LC_ALL=C grep -acE "$PAT" ../blob.bin || true)',
                       'n=$(tr -d \'\\000\' < ../blob.bin | LC_ALL=C grep -acE "$PAT" || true)',
                       'if [ "${n:-0}" -lt "${m:-0}" ]; then n=$m; fi', 'case $\'\\n\'"$F" in',
                       '*$\'\\n\'"$f:"*) ;;',
                       '*) if [ "${n:-0}" != 0 ]; then F="${F:+$F$\'\\n\'}$f:$n"; fi ;;',
                       'done < ../zero.lst', '[ "$T" = 0 ] && [ "$H" = 0 ] && [ "$BAD" = 0 ]'):
            self.assertIn(wanted, rest)

    def test_the_count_reads_the_bytes_and_the_bytes_without_zeros(self):
        """TASK-352 AC2: in both steps the larger of the two counts is taken, in the C locale."""
        for name, first, second in (
                (SEC_001, 'a=$(grep -acE "$PAT" "$1" || true)', 'b=$(tr -d \'\\000\' < "$1" | grep -acE "$PAT" || true)'),
                (SEC_002, 'a=$(grep -acE "$@" "$F" || true)', 'b=$(tr -d \'\\000\' < "$F" | grep -acE "$@" || true)')):
            lines = step(name)
            at = lines.index(first)
            self.assertEqual(lines[at + 1], second)
            self.assertEqual(lines[at + 2],
                             'if [ "${a:-0}" -ge "${b:-0}" ]; then echo "${a:-0}"; else echo "${b:-0}"; fi')
            self.assertLess(lines.index('export LC_ALL=C'), at)

    def test_each_text_of_a_commit_goes_through_the_count(self):
        """TASK-352 AC3: message, names and added lines of a commit, and both patterns of SEC-002."""
        for wanted in ('m=$(count "../c/$C.msg")', 'n=$(count "../c/$C.names")', 'a=$(count "../c/$C.added")'):
            self.assertIn(wanted, step(SEC_001))
        lines = step(SEC_002)
        self.assertEqual(len([x for x in lines if x.startswith(('e=$(count ', 'u=$(count -i '))]), 2)
        self.assertFalse([x for x in lines if x.startswith(('e=$(grep', 'u=$(grep'))])


if __name__ == '__main__':
    unittest.main()
