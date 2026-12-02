"""Unit tests of the file-mode check of aieos_bootstrap.evaluation._changed_paths (task TASK-192, DEF-0164): a changed path
must be a regular file (mode 100644 or 100755) on each side where it is present and be present on at least one side; anything
else (a symlink, a gitlink, a folder, a path found on neither side, a quoted name, an unreadable or out-of-form tree) refuses
the evaluation with reason "git"; a read cap refuses with reason "bound"; each object is read once, only through
"cat-file -p". Standard library only. Each test names the acceptance criteria it covers in its own docstring."""

import hashlib
import unittest
from unittest import mock

from aieos_bootstrap import evaluation

OK = {'exit': 0, 'err': b'', 'error': None}
FAILED = {'exit': 128, 'out': b'', 'err': b'fatal', 'error': None}


def oid(text):
    return hashlib.sha1(text.encode('utf-8'), usedforsecurity=False).hexdigest()


class World:
    """Objects held in memory: trees are written from entries (mode, name) or (mode, name, id), commits from a tree and
    parents. ``read`` answers ``cat-file -p <id>`` and the pinned diff-tree form, and keeps every call."""

    def __init__(self):
        self.objects = {}
        self.diffs = {}
        self.calls = []
        self.failing = set()

    def tree(self, entries, raw=None):
        lines = []
        for entry in entries:
            mode, name = entry[0], entry[1]
            ident = entry[2] if len(entry) > 2 else oid(mode + name)
            kind = {'040000': 'tree', '160000': 'commit'}.get(mode, 'blob')
            lines.append('%s %s %s\t%s\n' % (mode, kind, ident, name))
        data = raw if raw is not None else ''.join(lines).encode('utf-8')
        ident = oid('tree ' + repr(data))
        self.objects[ident] = data
        return ident

    def commit(self, tree, parents=(), paths=()):
        text = 'tree %s\n' % tree + ''.join('parent %s\n' % p for p in parents)
        text += 'author A <a> 1700000000 +0000\ncommitter A <a> 1700000000 +0000\n\nwork\n\nAIEOS-Task: TASK-192\n'
        ident = oid('commit ' + text)
        self.objects[ident] = text.encode('utf-8')
        self.diffs[ident] = b''.join(p.encode('utf-8') + b'\0' for p in paths)
        return ident

    def read(self, repo, args, *rest):
        self.calls.append(list(args))
        ident = args[-1]
        if ident in self.failing:
            return dict(FAILED)
        if args[0] == 'diff-tree' and ident in self.diffs:
            return dict(OK, out=self.diffs[ident])
        if args[:2] == ['cat-file', '-p'] and ident in self.objects:
            return dict(OK, out=self.objects[ident])
        return dict(FAILED)


class Base(unittest.TestCase):
    def setUp(self):
        self.w = World()

    def paths(self, commit):
        return evaluation._changed_paths(self.w.read, 'r', [commit])

    def one(self, new, old, path='a.py'):
        """A commit whose tree is ``new`` and whose parent's tree is ``old`` (entries), changing ``path``."""
        parent = self.w.commit(self.w.tree(old))
        return self.w.commit(self.w.tree(new), (parent,), [path])

    def refused(self, commit, reason='git', *words):
        with self.assertRaises(evaluation._Stop) as caught:
            self.paths(commit)
        text = ' '.join(caught.exception.findings)
        self.assertEqual(caught.exception.reason, reason, text)
        for word in words:
            self.assertIn(word, text)
        return text


class TheAllowedModes(Base):
    def test_a_regular_file_on_each_side_is_listed_and_a_mode_change_between_the_regular_modes_too(self):
        """TASK-192 AC1: a path with mode 100644 or 100755 on each side where it is present is a changed path."""
        self.assertEqual(self.paths(self.one([('100755', 'a.py')], [('100644', 'a.py')])), ['a.py'])
        self.assertEqual(self.paths(self.one([('100644', 'a.py')], [('100644', 'a.py')])), ['a.py'])

    def test_an_added_and_a_deleted_regular_file_are_listed(self):
        """TASK-192 AC1: a path present on one side only, as a regular file, is a changed path."""
        self.assertEqual(self.paths(self.one([('100644', 'a.py')], [('100644', 'b.py')])), ['a.py'])
        self.assertEqual(self.paths(self.one([('100644', 'b.py')], [('100644', 'a.py')])), ['a.py'])

    def test_a_root_commit_has_no_old_side(self):
        """TASK-192 AC1 and AC3: a commit with no parent is checked on its own tree only."""
        c = self.w.commit(self.w.tree([('100644', 'a.py')]), (), ['a.py'])
        self.assertEqual(self.paths(c), ['a.py'])
        c = self.w.commit(self.w.tree([('120000', 'a.py')]), (), ['a.py'])
        self.refused(c, 'git', 'a.py', 'new side', '120000')

    def test_a_path_in_a_folder_is_followed_down(self):
        """TASK-192 AC1: a path 'src/a.py' is looked up folder by folder."""
        inner = self.w.tree([('100644', 'a.py')])
        outer = self.w.tree([('040000', 'src', inner)])
        c = self.w.commit(outer, (self.w.commit(self.w.tree([])),), ['src/a.py'])
        self.assertEqual(self.paths(c), ['src/a.py'])


class TheRefusals(Base):
    def test_a_symlink_on_the_new_side(self):
        """TASK-192 AC2: mode 120000 on the new side refuses, naming the commit, the path, the side and the mode."""
        c = self.one([('120000', 'a.py')], [])
        self.refused(c, 'git', c, "'a.py'", 'new side', '120000')

    def test_a_symlink_on_the_old_side_that_is_deleted(self):
        """TASK-192 AC2: a symlink that the commit removes (present on the old side only) refuses."""
        c = self.one([('100644', 'b.py')], [('120000', 'a.py')])
        self.refused(c, 'git', 'old side', '120000')

    def test_a_gitlink(self):
        """TASK-192 AC2: mode 160000 (a submodule) refuses."""
        c = self.one([('160000', 'a.py')], [])
        self.refused(c, 'git', '160000')

    def test_a_regular_file_changed_into_a_symlink(self):
        """TASK-192 AC2: a regular file on the old side and a symlink on the new side refuses."""
        c = self.one([('120000', 'a.py')], [('100644', 'a.py')])
        self.refused(c, 'git', 'new side', '120000')

    def test_a_file_replaced_by_a_folder_and_the_reverse(self):
        """TASK-192 AC2: a path that is a folder on one side refuses (mode 040000)."""
        folder = self.w.tree([('100644', 'x')])
        self.refused(self.one([('040000', 'a.py', folder)], [('100644', 'a.py')]), 'git', '040000')
        self.refused(self.one([('100644', 'a.py')], [('040000', 'a.py', folder)]), 'git', 'old side', '040000')

    def test_a_symlink_inside_an_open_folder(self):
        """TASK-192 AC2: the symlink 'src/link' (a path under a folder that the governor leaves open) refuses."""
        inner = self.w.tree([('120000', 'link')])
        outer = self.w.tree([('040000', 'src', inner)])
        c = self.w.commit(outer, (self.w.commit(self.w.tree([])),), ['src/link'])
        self.refused(c, 'git', "'src/link'", '120000')

    def test_a_component_that_is_not_a_folder(self):
        """TASK-192 AC2: 'a/b' where 'a' is a file on one side refuses (the mode of 'a' is shown)."""
        inner = self.w.tree([('100644', 'b')])
        c = self.one([('100644', 'a')], [('040000', 'a', inner)], 'a/b')
        self.refused(c, 'git', 'not-a-tree:100644')

    def test_a_path_on_neither_side(self):
        """TASK-192 AC2: a listed path that no tree holds refuses (the listing and the trees do not agree)."""
        c = self.one([('100644', 'b.py')], [('100644', 'c.py')], 'a.py')
        self.refused(c, 'git', 'neither side')

    def test_a_merge_still_refuses_with_its_reason(self):
        """TASK-192 AC2: a commit with two parents refuses with reason "merge", as before."""
        t = self.w.tree([('100644', 'a.py')])
        c = self.w.commit(t, (self.w.commit(t), self.w.commit(self.w.tree([]))), ['a.py'])
        self.refused(c, 'merge')


class TheListingForms(Base):
    def test_a_quoted_name_in_the_listing(self):
        """TASK-192 AC4: a name that git prints in C quotes (a non-ASCII name, a tab) is not matched and refuses; the known
        limit is that such a path is refused."""
        raw = ('100644 blob %s\t"caf\\303\\251.txt"\n' % oid('x')).encode('utf-8')
        c = self.w.commit(self.w.tree([], raw=raw), (self.w.commit(self.w.tree([])),), ['café.txt'])
        self.refused(c, 'git', 'out of form')

    def test_a_tree_out_of_form(self):
        """TASK-192 AC4: a line that is not '<mode> <type> <id><TAB><name>' refuses; so do a repeated name, a short id, a
        bad mode, an empty name and bytes that are not UTF-8."""
        base = self.w.commit(self.w.tree([]))
        good = '100644 blob %s\ta.py\n' % oid('x')
        ident = oid('x').encode()
        for raw in (b'garbage\n', (good + good).encode(), b'100644 blob abc\ta.py\n', b'10064 blob ' + ident + b'\ta.py\n',
                    b'100644 blob ' + ident + b'\ta\xff.py\n', b'100644 blob ' + ident + b'\t\n'):
            c = self.w.commit(self.w.tree([], raw=raw), (base,), ['a.py'])
            self.refused(c, 'git')

    def test_an_unreadable_tree(self):
        """TASK-192 AC4: a tree whose read fails (exit not 0) refuses with reason "git", naming the tree."""
        c = self.one([('100644', 'a.py')], [('100644', 'a.py')])
        tree = [x for x in self.w.objects[c].decode().split('\n') if x.startswith('tree ')][0][5:]
        self.w.failing.add(tree)
        self.refused(c, 'git', tree)

    def test_an_unreadable_parent_commit(self):
        """TASK-192 AC4: a parent commit whose read fails refuses with reason "git"."""
        c = self.one([('100644', 'a.py')], [('100644', 'a.py')])
        parent = [x for x in self.w.objects[c].decode().split('\n') if x.startswith('parent ')][0][7:]
        self.w.failing.add(parent)
        self.refused(c, 'git', parent)


class TheReads(Base):
    def test_every_object_is_read_once_and_only_through_cat_file_p(self):
        """TASK-192 AC5: each object id is read once (the two sides share a tree id, and two paths share a folder), and
        every read is "cat-file -p <id>" or the pinned diff-tree form; no other form is used."""
        inner = self.w.tree([('100644', 'a.py'), ('100644', 'b.py')])
        outer = self.w.tree([('040000', 'src', inner)])
        parent = self.w.commit(outer)
        c = self.w.commit(outer, (parent,), ['src/a.py', 'src/b.py'])
        self.assertEqual(self.paths(c), ['src/a.py', 'src/b.py'])
        reads = [tuple(a) for a in self.w.calls if a[0] == 'cat-file']
        self.assertEqual(len(reads), len(set(reads)), reads)
        self.assertTrue(all(a[:2] == ('cat-file', '-p') for a in reads))
        self.assertEqual([a for a in self.w.calls if a[0] != 'cat-file'], [evaluation.DIFF_FORM + [c]])

    def test_the_read_cap_refuses_with_bound(self):
        """TASK-192 AC3: more objects than MAX_OBJECT_READS refuse with reason "bound"; exactly the cap passes. One path at
        the top of two trees needs four reads (the commit, its parent, the two trees)."""
        c = self.one([('100644', 'a.py')], [('100644', 'b.py')])
        self.assertEqual(evaluation.MAX_OBJECT_READS, 512)
        with mock.patch.object(evaluation, 'MAX_OBJECT_READS', 4):
            self.assertEqual(self.paths(c), ['a.py'])
        with mock.patch.object(evaluation, 'MAX_OBJECT_READS', 3):
            self.refused(c, 'bound', '3 objects')

    def test_the_commits_that_the_walk_read_are_not_read_again(self):
        """TASK-192 AC5: commits that _task_commits read are passed on in the chain's ``raw``; they cost no second read."""
        c = self.one([('100644', 'a.py')], [('100644', 'b.py')])
        chain = evaluation._Chain()
        chain.append(c)
        chain.raw[c] = self.w.objects[c]
        evaluation._changed_paths(self.w.read, 'r', chain)
        self.assertNotIn(['cat-file', '-p', c], self.w.calls)


if __name__ == '__main__':
    unittest.main()
