"""Unit tests of the file-mode check of aieos_bootstrap.evaluation._changed_paths (task TASK-192, DEF-0164; the raw tree
read of DEF-0166, task TASK-250): a changed path must be a regular file (mode 100644 or 100755) on each side where it is
present and be present on at least one side; anything else (a symlink, a gitlink, a folder, a path found on neither side,
an unreadable or out-of-form tree) refuses the evaluation with reason "git"; a read cap refuses with reason "bound"; each
object is read once, a commit through "cat-file -p" and a tree through "cat-file -t" and then "cat-file tree"; an id
read as a tree that is not a tree refuses. Standard library only. Each test
names the acceptance criteria it covers in its own docstring."""

import hashlib
import unittest
from unittest import mock

from aieos_bootstrap import evaluation

OK = {'exit': 0, 'err': b'', 'error': None}
FAILED = {'exit': 128, 'out': b'', 'err': b'fatal', 'error': None}


def oid(text):
    return hashlib.sha1(text.encode('utf-8'), usedforsecurity=False).hexdigest()


def entry(mode, name, ident):
    """One entry of a tree's raw bytes; ``name`` is text or bytes."""
    raw = name if isinstance(name, bytes) else name.encode('utf-8')
    return mode.lstrip('0').encode('ascii') + b' ' + raw + b'\0' + bytes.fromhex(ident)


class World:
    """Objects held in memory: trees are written from entries (mode, name) or (mode, name, id), commits from a tree and
    parents. ``read`` answers ``cat-file -t``, ``cat-file -p`` of a commit, ``cat-file tree`` of a tree and the pinned
    diff-tree form, and keeps every call. As Git does, ``cat-file tree`` of a commit or tag id gives the bytes of
    its tree; ``tags`` maps a tag id to a tree id, ``types`` maps an id to the whole result of its ``cat-file -t``."""

    def __init__(self):
        self.commits = {}
        self.trees = {}
        self.diffs = {}
        self.calls = []
        self.failing = set()
        self.tags = {}
        self.types = {}

    def kind(self, ident):
        for held, name in ((self.commits, b'commit\n'), (self.trees, b'tree\n'), (self.tags, b'tag\n')):
            if ident in held:
                return dict(OK, out=name)
        return dict(FAILED)

    def followed(self, ident):
        if ident in self.commits:
            return self.commits[ident].split(b'\n', 1)[0][5:].decode('ascii')
        return self.tags.get(ident, ident)

    def tree(self, entries, raw=None):
        parts = []
        for item in entries:
            mode, name = item[0], item[1]
            parts.append(entry(mode, name, item[2] if len(item) > 2 else oid(mode + repr(name))))
        data = raw if raw is not None else b''.join(parts)
        ident = oid('tree ' + repr(data))
        self.trees[ident] = data
        return ident

    def commit(self, tree, parents=(), paths=()):
        text = 'tree %s\n' % tree + ''.join('parent %s\n' % p for p in parents)
        text += 'author A <a> 1700000000 +0000\ncommitter A <a> 1700000000 +0000\n\nwork\n\nAIEOS-Task: TASK-192\n'
        ident = oid('commit ' + text)
        self.commits[ident] = text.encode('utf-8')
        self.diffs[ident] = b''.join(p.encode('utf-8') + b'\0' for p in paths)
        return ident

    def read(self, repo, args, *rest):
        self.calls.append(list(args))
        ident = args[-1]
        if ident in self.failing:
            return dict(FAILED)
        if args[0] == 'diff-tree' and ident in self.diffs:
            return dict(OK, out=self.diffs[ident])
        if args[:2] == ['cat-file', '-p'] and ident in self.commits:
            return dict(OK, out=self.commits[ident])
        if args[:2] == ['cat-file', '-t']:
            return dict(self.types.get(ident) or self.kind(ident))
        if args[:2] == ['cat-file', 'tree'] and self.followed(ident) in self.trees:
            return dict(OK, out=self.trees[self.followed(ident)])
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
    def test_a_name_that_git_would_quote_is_an_entry(self):
        """TASK-250 AC1: a non-ASCII name and a name with a tab, a quote or a backslash are changed paths like any
        other, at the top and in a folder."""
        for name in ('café.txt', 'tiếng Việt.md', 'a\tb.py', 'say "x".py', 'a\\b.py'):
            self.assertEqual(self.paths(self.one([('100644', name)], [], name)), [name])
        inner = self.w.tree([('100644', '日本.txt')])
        outer = self.w.tree([('040000', 'naïve', inner)])
        c = self.w.commit(outer, (self.w.commit(self.w.tree([])),), ['naïve/日本.txt'])
        self.assertEqual(self.paths(c), ['naïve/日本.txt'])

    def test_a_neighbour_of_any_bytes_does_not_refuse(self):
        """TASK-250 AC1: another entry whose name is not UTF-8 or holds a control character refuses nothing."""
        new = [('100644', 'a.py'), ('100644', b'\xff\xfe'), ('100644', 'x\ny')]
        self.assertEqual(self.paths(self.one(new, [])), ['a.py'])

    def test_a_tree_out_of_form(self):
        """TASK-250 AC2: after a valid entry "a.py", bytes that are not an entry refuse, as do a repeated name, a short
        id, a mode that is not octal digits, an empty name and a name with "/"."""
        base = self.w.commit(self.w.tree([]))
        good = entry('100644', 'a.py', oid('x'))
        other = entry('100644', 'b.py', oid('y'))
        bad = (b'garbage', other[:-1], b'1006x4 b.py\0' + b'\1' * 20, b'100644 \0' + b'\1' * 20,
               b'100644 a/b\0' + b'\1' * 20, b'100644 b.py', b'644 b.py\0' + b'\1' * 20)
        for raw, word in [(good, 'twice')] + [(item, 'out of form') for item in bad]:
            c = self.w.commit(self.w.tree([], raw=good + raw), (base,), ['a.py'])
            self.refused(c, 'git', word)

    def test_an_unreadable_tree(self):
        """TASK-192 AC4: a tree whose read fails (exit not 0) refuses with reason "git", naming the tree."""
        c = self.one([('100644', 'a.py')], [('100644', 'a.py')])
        tree = [x for x in self.w.commits[c].decode().split('\n') if x.startswith('tree ')][0][5:]
        self.w.failing.add(tree)
        self.refused(c, 'git', tree)

    def test_an_unreadable_parent_commit(self):
        """TASK-192 AC4: a parent commit whose read fails refuses with reason "git"."""
        c = self.one([('100644', 'a.py')], [('100644', 'a.py')])
        parent = [x for x in self.w.commits[c].decode().split('\n') if x.startswith('parent ')][0][7:]
        self.w.failing.add(parent)
        self.refused(c, 'git', parent)


class WhatIsReadAsATreeIsATree(Base):
    def inner(self):
        return self.w.tree([('100644', 'a.py')])

    def through(self, ident):
        """A commit that changes "src/a.py" where the folder entry "src" names ``ident``."""
        outer = self.w.tree([('040000', 'src', ident)])
        return self.w.commit(outer, (self.w.commit(self.w.tree([])),), ['src/a.py'])

    def test_a_folder_entry_that_names_a_commit(self):
        """TASK-250 AC3: Git would follow the commit to its tree; the type is checked first and refuses."""
        named = self.w.commit(self.inner())
        self.refused(self.through(named), 'git', named, 'read as a tree', 'commit')
        self.assertNotIn(['cat-file', 'tree', named], self.w.calls)

    def test_a_folder_entry_that_names_a_tag(self):
        """TASK-250 AC3: a tag id is refused in the same way."""
        named = oid('a tag')
        self.w.tags[named] = self.inner()
        self.refused(self.through(named), 'git', named, 'read as a tree', 'tag')
        self.assertNotIn(['cat-file', 'tree', named], self.w.calls)

    def test_a_tree_line_that_names_a_commit(self):
        """TASK-250 AC3: the "tree" line of a commit that names a commit refuses."""
        named = self.w.commit(self.inner())
        c = self.w.commit(named, (self.w.commit(self.w.tree([])),), ['a.py'])
        self.refused(c, 'git', named, 'read as a tree', 'commit')

    def test_an_id_already_read_as_a_commit_is_still_asked(self):
        """TASK-250 AC3: a "tree" line that names the parent, which was read as a commit, refuses: the type is not taken
        from the cache."""
        parent = self.w.commit(self.inner())
        c = self.w.commit(parent, (parent,), ['a.py'])
        self.refused(c, 'git', parent, 'read as a tree', 'commit')
        self.assertIn(['cat-file', '-t', parent], self.w.calls)

    def test_a_type_that_cannot_be_read_or_is_out_of_form(self):
        """TASK-250 AC3: a failed "cat-file -t" and an answer that is not exactly "tree" and a newline refuse."""
        folder = self.inner()
        c = self.through(folder)
        self.w.types[folder] = FAILED
        self.refused(c, 'git', 'cat-file -t ' + folder, 'exited')
        for out in (b'tree', b'tree\n\n', b'Tree\n', b'', b'blob\n'):
            self.w.types[folder] = dict(OK, out=out)
            self.refused(c, 'git', folder, 'read as a tree')
        del self.w.types[folder]
        self.assertEqual(self.paths(c), ['src/a.py'])


class TheReads(Base):
    def test_every_object_is_read_once_a_commit_by_p_and_a_tree_by_tree(self):
        """TASK-192 AC5, TASK-250 AC3: each object is read once (the two sides share a tree id, and two paths share a
        folder); a commit is read with "cat-file -p", a tree with "cat-file -t" and then "cat-file tree", and no other
        form is used but the pinned diff-tree form."""
        inner = self.w.tree([('100644', 'a.py'), ('100644', 'b.py')])
        outer = self.w.tree([('040000', 'src', inner)])
        parent = self.w.commit(outer)
        c = self.w.commit(outer, (parent,), ['src/a.py', 'src/b.py'])
        self.assertEqual(self.paths(c), ['src/a.py', 'src/b.py'])
        self.assertEqual(self.w.calls, [evaluation.DIFF_FORM + [c], ['cat-file', '-p', c], ['cat-file', '-p', parent],
                                        ['cat-file', '-t', outer], ['cat-file', 'tree', outer],
                                        ['cat-file', '-t', inner], ['cat-file', 'tree', inner]])

    def test_the_read_cap_refuses_with_bound(self):
        """TASK-192 AC3: more objects than MAX_OBJECT_READS refuse with reason "bound"; exactly the cap passes. One path at
        the top of two trees needs four reads (the commit, its parent, the two trees)."""
        c = self.one([('100644', 'a.py')], [('100644', 'b.py')])
        with mock.patch.object(evaluation, 'MAX_OBJECT_READS', 4):
            self.assertEqual(self.paths(c), ['a.py'])
        with mock.patch.object(evaluation, 'MAX_OBJECT_READS', 3):
            self.refused(c, 'bound', '3 objects')

    def deep(self, folders):
        """A commit that changes one file ``folders`` folders deep, whose parent has the same tree: it reads two commits
        and folders + 1 trees."""
        ident = self.w.tree([('100644', 'a.py')])
        for _ in range(folders):
            ident = self.w.tree([('040000', 'd', ident)])
        path = 'd/' * folders + 'a.py'
        return self.w.commit(ident, (self.w.commit(ident),), [path]), path

    def test_the_real_cap_of_512_objects(self):
        """TASK-250 AC4: with the real cap, 512 objects pass and 513 refuse: the cap counts objects, not reads."""
        self.assertEqual(evaluation.MAX_OBJECT_READS, 512)
        c, path = self.deep(509)
        self.assertEqual(self.paths(c), [path])
        reads = [a for a in self.w.calls if a[0] == 'cat-file']
        self.assertEqual((len({a[-1] for a in reads}), len(reads)), (512, 1022))
        c, path = self.deep(510)
        self.refused(c, 'bound', '512 objects')

    def test_the_commits_that_the_walk_read_are_not_read_again(self):
        """TASK-192 AC5: commits that _task_commits read are passed on in the chain's ``raw``; they cost no second read."""
        c = self.one([('100644', 'a.py')], [('100644', 'b.py')])
        chain = evaluation._Chain()
        chain.append(c)
        chain.raw[c] = self.w.commits[c]
        evaluation._changed_paths(self.w.read, 'r', chain)
        self.assertNotIn(['cat-file', '-p', c], self.w.calls)


if __name__ == '__main__':
    unittest.main()
