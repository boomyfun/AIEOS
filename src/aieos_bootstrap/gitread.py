"""The Git reader of gov-AIEOS (task TASK-024; constitution INV-001; specification 4 revision 3, section 7 item 4 and
section 12 point 4; DEF-0030): the first piece of the core's caller, and INV-001's single process wrapper.

INV-001 allows a process only "through one wrapper with a pinned list of allowed executables". This module is that
wrapper. Its pinned list is [git], and git runs only with one of six read-only subcommands, each in a fixed form
(cat-file in three forms, rev-list and diff-tree in two):

- rev-parse: ["rev-parse", "--verify", "--end-of-options", <name>], the name an object id, HEAD, or "refs/heads/" followed by
  one branch name that is_base_name accepts (specification 7 revision 5, section 5: the launcher's base-tip check; TASK-106);
- cat-file: ["cat-file", "-p", <id>], ["cat-file", "-t", <id>] or, for the raw bytes of a tree (TASK-229, DEF-0061 L2;
  scope_reconcile's tree walk), ["cat-file", "tree", <id>];
- rev-list: ["rev-list", "--parents", "-n", "1", <id>] or, for the commits reachable from one with one start of git
  (TASK-386, DEF-0233; startup's walk), ["rev-list", "--header", "-n", <limit>, <id>], the limit plain digits from 1 to
  MAX_LISTED;
- diff-tree: ["diff-tree", "--no-commit-id", "--name-only", "-r", "--no-renames", "--no-ext-diff", "--no-textconv",
  "-z", "--root", <id>], or, for a merge read against its first parent (TASK-228, DEF-0061 L1; specification 4 section 7
  item 2), the same options without "--root" followed by two object ids, the first parent and then the commit;
- status (TASK-109, DEF-0101, specification 7 revision 7: the launcher's untouched-root check): the constant STATUS_HEAD,
  ["status", "--porcelain=v1", "-z", "--no-renames", "--untracked-files=all", "--ignore-submodules=all", "--", "."],
  followed by exactly one argument, ":(exclude)" and a name that is_state_name accepts (the project-state directory,
  which the caller builds; this module holds no such name);
- config (TASK-110, DEF-0101, specification 7 revision 8: the launcher's configuration read, made before the status
  read): the constant CONFIG_LIST, ["config", "--list", "-z"], and nothing else;

where an object id is 40 or 64 lowercase hexadecimal characters. Anything else is refused before any process starts
(fail closed). A further executable or subcommand is a change to this module and to the workflow's pattern rule for
it (the CI workflow's revision 8, now revision 17), each under its own decision.

``run(repo, args, timeout)`` starts git with no shell, the standard input closed, a pinned working directory (the
repository given) and a timeout, and closes git's own ways of starting other programs by fixed options: no pager,
core.fsmonitor off, core.hooksPath the null device, diff.external empty, and an environment built from nothing but
PATH, SYSTEMROOT (only when present, for Windows), GIT_CONFIG_NOSYSTEM, GIT_CONFIG_GLOBAL (the null device),
GIT_TERMINAL_PROMPT, GIT_OPTIONAL_LOCKS ("0", so git refreshes no index), GIT_NO_LAZY_FETCH ("1", so a partial clone
starts no fetch) and LC_ALL. It refuses, before any process starts, when the PATH it would pass is empty or, split by
os.pathsep, has an entry that is empty or not an absolute path, since on POSIX git would then be looked up relative
to the repository (erratum E1 of the contract, decision D-580). Since TASK-176 it also
refuses a PATH that holds a NUL byte, and a repository path that begins with two separators (a UNC or device path),
before the file system is looked at; a mapped network drive letter still passes. It
returns the exit code and the output as bytes,
and raises nothing for a refused form, a timeout or a git that cannot be started.

``parse_commit(data)`` and ``parse_paths(data)`` are pure: they turn the bytes of "cat-file -p" of a commit and of the
diff-tree form into values, and give an error, never an exception, for bytes out of form. ``parse_listed(data)`` is
pure too: from the "rev-list --header" form it gives the bytes of each commit that hash to the commit's own id, and
leaves every other record out.

Readings (the implementer's, for the decision agent's ruling, not the contract's own words):
- A commit's header lines are, in order, one tree line, any parent lines, one author line and one committer line,
  then any further header lines of the form "<key> <value>" (the key lowercase letters and hyphens, as git's encoding,
  gpgsig and mergetag), each optionally followed by continuation lines that begin with a space; such further lines
  are accepted and not returned. Anything else is a header line out of form.
- The trailers are taken from the message's last paragraph as the contract states it, including when that paragraph
  is the message's only one. git's own rule differs: it treats a message's first paragraph as the subject, so a
  one-line message "Key: value" has no trailer for git but one here. A caller that relies on a trailer must check
  that the message has a body (carried to DEF-0030).
- Bytes of the paths form that do not end with NUL keep their last name, so truncated output parses without error; a
  caller checks run's exit and error before parsing.

Limits (TASK-024 AC10): git is trusted as the operating system finds it, by its name, not by a pinned path or hash
(on Windows a git program placed in a place that process creation searches before PATH, such as the directory of the
Python program or the current directory of the calling process, would be found first), with the caller's PATH taken
as given once every entry of it is absolute; on Windows the program search does not use the PATH passed to git, so
the refusal of an empty or relative PATH entry closes that route on POSIX only; the repository's own configuration
is still read by git, and the fixed options override only the keys named above; GIT_NO_LAZY_FETCH is ignored by a
git older than 2.44, and GIT_CONFIG_GLOBAL by one older than 2.32; core.hooksPath has no test of effect, since none
of the six subcommands runs a hook; output is not capped in size, and cat-file reads whatever object an id names;
the repository path is the caller's; the parsers check form, not that a commit exists or is reachable;
no caller exists yet (as TASK-024 first stated; the launcher has called this module since TASK-086). The fifth form
(TASK-109) adds one limit: ``status`` is the first form that can make git start a program named in configuration. No
repository content can define a filter driver, but a driver named in the clone's own .git/config (or a file it
includes, or the configuration a linked worktree shares) is started for files whose attributes name it when their stat
data changed, and this module cannot override driver names it does not know; the fixed options above do not close that
route. Since TASK-110 the launcher reads the configuration first, with the sixth form, and refuses the launch when a
key begins with "filter." or equals "core.worktree" (matched on the key text only; the limits of that read are the
launcher's, in specification 7 revision 8, section 5). The limits of that read, in plain words: (1) the configuration
and the status are two reads made one after the other, not atomically; (2) a key is matched by its text, never by
whether a file uses the driver, so a clone that names a driver and uses none is refused; (3) other keys change what
the status read counts and are not refused (an ignore, sparse-checkout, line-ending or attributes key among them);
(4) the user's own global ignore file is meant not to be read, and whether git on a machine finds a home directory
is not checked; (5) if a later git removes the ``--list`` spelling the read fails and the launch is refused (per git's
documentation, not run here); (6) a bare clone is not refused by the configuration read, since the status read refuses
it; (7) a partial clone can make a git before 2.44 start a lazy fetch, which can start the programs the transport names
(per git's documentation, not run here), and refusing partial-clone keys is not done. Three other ways were weighed and are not used, because each
closes only part of the risk: a read of .gitattributes at HEAD (it misses .git/info/attributes and costs a tree read),
-c core.attributesFile and git's --attr-source (each would also change the existing forms and the line-ending
handling).
INV-001's text is unchanged; this is a limit for its review part, carried to DEF-0101. The name
rule accepts any name that begins with "." (such as ".github"), so the caller must pass the right name. The status
form needs a git that honours GIT_OPTIONAL_LOCKS (2.15 or later; that floor is for this variable only) and accepts
--no-renames, --untracked-files=all and --ignore-submodules=all on status; the version in which each option appeared
is not stated here, no floor is claimed for the whole form, and the version is not checked; a git that refuses an
option exits non-zero, which the caller reads as a refusal.
The module opens, writes and removes no file, reads no clock, and reads the environment only
for PATH and SYSTEMROOT.
"""

import hashlib
import os
import re
import subprocess

SUBCOMMANDS = ('cat-file', 'diff-tree', 'rev-list', 'rev-parse', 'status', 'config')
MAX_TIMEOUT = 120
MAX_LISTED = 100000
LIMIT = re.compile(r'[1-9][0-9]{0,5}')
OBJECT_ID = re.compile(r'[0-9a-f]{40}|[0-9a-f]{64}')
DIFF_TREE = ['diff-tree', '--no-commit-id', '--name-only', '-r', '--no-renames', '--no-ext-diff', '--no-textconv', '-z',
             '--root']
DIFF_PARENT = DIFF_TREE[:-1]
STATUS_HEAD = ['status', '--porcelain=v1', '-z', '--no-renames', '--untracked-files=all', '--ignore-submodules=all', '--',
               '.']
CONFIG_LIST = ['config', '--list', '-z']
EXCLUDE_MAGIC = ':(exclude)'
FIXED_OPTIONS = ['--no-pager', '-c', 'core.fsmonitor=false', '-c', 'core.hooksPath=' + os.devnull, '-c',
                 'diff.external=', '-c', 'core.pager=cat']
HEADER_KEY = re.compile(r'[a-z][a-z-]*')
TRAILER = re.compile(r'([A-Za-z0-9-]+): (.*)')


def _result(exit_code, out, err, error):
    return {'exit': exit_code, 'out': out, 'err': err, 'error': error}


def _is_id(s):
    return OBJECT_ID.fullmatch(s) is not None


BASE_NAME_CHARS = re.compile(r'[A-Za-z0-9._/-]{1,100}')
BRANCH_PREFIX = 'refs/heads/'


def is_base_name(name):
    """Whether name is one base branch name of specification 7 revision 5 (section 5): a str of 1 to 100 ASCII letters,
    digits, ".", "_", "-" and "/"; split on "/", every part is non-empty, begins with a letter or a digit and does not end
    in "." or ".lock"; and ".." occurs nowhere. The rule is stricter than git's own (TASK-106 AC3). Pure: it starts no
    process and reads nothing."""
    if type(name) is not str or BASE_NAME_CHARS.fullmatch(name) is None or '..' in name:
        return False
    for part in name.split('/'):
        if not part or not part[0].isalnum() or part.endswith('.') or part.endswith('.lock'):
            return False
    return True


STATE_NAME_CHARS = re.compile(r'[A-Za-z0-9._-]{2,40}')


def is_state_name(name):
    """Whether name is one state-directory name of the status form (TASK-109 AC1): a str of 2 to 40 ASCII letters,
    digits, ".", "_" and "-", whose first character is ".", with at least one letter or digit, and ".." nowhere (a "/"
    is outside the set). The rule does not say which name is the right one. Pure: it starts no process and reads
    nothing."""
    if type(name) is not str or STATE_NAME_CHARS.fullmatch(name) is None or '..' in name or name[0] != '.':
        return False
    return any(c.isalnum() for c in name)


def _is_branch_ref(s):
    return s.startswith(BRANCH_PREFIX) and is_base_name(s[len(BRANCH_PREFIX):])


def form_error(repo, args, timeout):
    """Why repo, args and timeout are not a pinned form, or None when they are one (TASK-024 AC1). A repo that begins
    with two separators (backslash or slash, in any combination) is refused before the file system is looked at, so no
    network or device path is looked up; a mapped network drive letter still passes (TASK-176 AC4)."""
    # exact types, not subclasses: a subclass of list or str could compare or iterate otherwise than it indexes
    if type(repo) is not str or not os.path.isabs(repo):
        return 'repo is not an absolute path'
    if repo[:2] in ('\\\\', '//', '\\/', '/\\'):
        return 'repo begins with two separators'
    if not os.path.isdir(repo):
        return 'repo is not an existing directory'
    if type(timeout) not in (int, float) or not 0 < timeout <= MAX_TIMEOUT:
        return 'timeout is not a number of seconds greater than 0 and at most %d' % MAX_TIMEOUT
    if type(args) is not list or not args or not all(type(a) is str for a in args):
        return 'args is not a non-empty list of strings'
    sub = args[0]
    if sub not in SUBCOMMANDS:
        return 'subcommand not in the pinned list'
    if sub == 'rev-parse':
        ok = len(args) == 4 and args[1:3] == ['--verify', '--end-of-options'] and (args[3] == 'HEAD' or _is_id(args[3]) or _is_branch_ref(args[3]))
    elif sub == 'cat-file':
        ok = len(args) == 3 and args[1] in ('-p', '-t', 'tree') and _is_id(args[2])
    elif sub == 'rev-list':
        ok = len(args) == 5 and _is_id(args[4]) and (args[1:4] == ['--parents', '-n', '1'] or (
            args[1:3] == ['--header', '-n'] and LIMIT.fullmatch(args[3]) is not None and int(args[3]) <= MAX_LISTED))
    elif sub == 'diff-tree':
        ok = ((len(args) == len(DIFF_TREE) + 1 and args[:-1] == DIFF_TREE and _is_id(args[-1]))
              or (len(args) == len(DIFF_PARENT) + 2 and args[:-2] == DIFF_PARENT and _is_id(args[-2])
                  and _is_id(args[-1])))
    elif sub == 'status':
        ok = (len(args) == len(STATUS_HEAD) + 1 and args[:-1] == STATUS_HEAD and args[-1].startswith(EXCLUDE_MAGIC)
              and is_state_name(args[-1][len(EXCLUDE_MAGIC):]))
    elif sub == 'config':
        ok = args == CONFIG_LIST
    else:
        ok = False
    if not ok:
        return 'args are not the fixed form of %s' % sub
    return None


def environment():
    """The environment git runs with: built from nothing but the keys TASK-024 AC2 names."""
    env = {'PATH': os.environ.get('PATH', '')}
    if 'SYSTEMROOT' in os.environ:
        env['SYSTEMROOT'] = os.environ['SYSTEMROOT']
    env['GIT_CONFIG_NOSYSTEM'] = '1'
    env['GIT_CONFIG_GLOBAL'] = os.devnull
    env['GIT_TERMINAL_PROMPT'] = '0'
    env['GIT_OPTIONAL_LOCKS'] = '0'
    env['GIT_NO_LAZY_FETCH'] = '1'
    env['LC_ALL'] = 'C'
    return env


def path_error(path):
    """Why the PATH git would get is refused, or None (erratum E1; TASK-176 AC2): it must hold no NUL byte, be non-empty
    and have every entry absolute. No pinned args form can hold a NUL: each argument is a literal or passes a full match
    (an object id, is_base_name through the branch ref, is_state_name), and a repo path holding a NUL is refused as not
    an existing directory."""
    if '\0' in path:
        return 'PATH holds a NUL byte'
    entries = path.split(os.pathsep)
    if not path or any(not e or not os.path.isabs(e) for e in entries):
        return 'PATH has an empty or relative entry'
    return None


def run(repo, args, timeout=30):
    """Run git with one pinned form (TASK-024 AC1 to AC3): a mapping with exactly the keys exit, out, err and error."""
    why = form_error(repo, args, timeout)
    env = environment()
    if why is None:
        why = path_error(env['PATH'])
    if why is not None:
        return _result(None, b'', b'', why)
    try:
        p = subprocess.run(['git'] + FIXED_OPTIONS + ['-C', repo] + list(args), shell=False, stdin=subprocess.DEVNULL,
                           capture_output=True, cwd=repo, timeout=timeout, check=False, env=env)
    except subprocess.TimeoutExpired:
        return _result(None, b'', b'', 'timeout')
    except OSError as e:
        return _result(None, b'', b'', 'git could not be started (%s)' % type(e).__name__)
    return _result(p.returncode, p.stdout, p.stderr, None)


def _commit_error(why):
    return {'tree': None, 'parents': [], 'author': None, 'committer': None, 'message': '', 'trailers': [], 'error': why}


def trailers(message):
    """The [key, value] pairs of the message's last paragraph when every line of it is "<key>: <value>", else [].
    A value may be empty ("<key>: "); the one reader of these pairs, scope_reconcile, refuses an empty AIEOS-Task value
    as out of form (TASK-176 AC5)."""
    paragraphs = [p for p in message.strip('\n').split('\n\n') if p.strip('\n')]
    if not paragraphs:
        return []
    out = []
    for line in paragraphs[-1].strip('\n').split('\n'):
        m = TRAILER.fullmatch(line)
        if m is None:
            return []
        out.append([m.group(1), m.group(2)])
    return out


def parse_commit(data):
    """The values of a commit object's bytes, as "git cat-file -p" prints them (TASK-024 AC4)."""
    if not isinstance(data, bytes):
        return _commit_error('data is not bytes')
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        return _commit_error('data is not UTF-8')
    head, sep, message = text.partition('\n\n')
    if not sep:
        return _commit_error('no empty line after the header')
    lines = head.split('\n')
    i = 0
    if i >= len(lines) or not lines[i].startswith('tree ') or not _is_id(lines[i][5:]):
        return _commit_error('no tree line, or a tree line out of form')
    tree = lines[i][5:]
    i += 1
    parents = []
    while i < len(lines) and lines[i].startswith('parent '):
        if not _is_id(lines[i][7:]):
            return _commit_error('a parent line out of form')
        parents.append(lines[i][7:])
        i += 1
    values = {}
    for key in ('author', 'committer'):
        if i >= len(lines) or not lines[i].startswith(key + ' ') or not lines[i][len(key) + 1:]:
            return _commit_error('no %s line, or a %s line out of form' % (key, key))
        values[key] = lines[i][len(key) + 1:]
        i += 1
    while i < len(lines):
        key, space, value = lines[i].partition(' ')
        if not space or HEADER_KEY.fullmatch(key) is None or key in ('tree', 'parent', 'author', 'committer'):
            return _commit_error('a header line out of form')
        i += 1
        while i < len(lines) and lines[i].startswith(' '):
            i += 1
    return {'tree': tree, 'parents': parents, 'author': values['author'], 'committer': values['committer'],
            'message': message, 'trailers': trailers(message), 'error': None}


def _is_commit(data, object_id):
    """Whether data are the bytes of the commit that object_id names: their hash as a commit, SHA-1 for an id of 40
    characters and SHA-256 for one of 64, is the id (TASK-386)."""
    text = b'commit %d\0' % len(data) + data
    if len(object_id) == 64:
        return hashlib.sha256(text).hexdigest() == object_id
    return hashlib.sha1(text, usedforsecurity=False).hexdigest() == object_id


def parse_listed(data):
    """{id: bytes} from the bytes of the "rev-list --header" form: git prints for each commit its id, its header, an
    empty line and its message with four spaces before each line, and ends it with NUL. A commit's own bytes are put
    together from them, and a commit is given only when they hash to its id; any other record is left out, without an
    error, so a caller reads that commit by itself (TASK-386)."""
    out = {}
    for record in data.split(b'\0') if isinstance(data, bytes) else ():
        name, _, rest = record.partition(b'\n')
        head, sep, message = rest.partition(b'\n\n')
        if OBJECT_ID.fullmatch(name.decode('latin-1')) is None:
            continue
        lines = [line[4:] if line.startswith(b'    ') else line for line in message.split(b'\n')]
        whole = head + sep + b'\n'.join(lines)
        for one in (whole, whole + b'\n', whole[:-1]):
            if _is_commit(one, name.decode('ascii')):
                out[name.decode('ascii')] = one
                break
    return out


def parse_paths(data):
    """The changed paths in the bytes of the diff-tree form, NUL-separated (TASK-024 AC5)."""
    if not isinstance(data, bytes):
        return {'paths': [], 'error': 'data is not bytes'}
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        return {'paths': [], 'error': 'data is not UTF-8'}
    names = text.split('\0')
    if names and names[-1] == '':
        names = names[:-1]
    if any(n == '' for n in names):
        return {'paths': [], 'error': 'an empty name before the last NUL'}
    return {'paths': names, 'error': None}
