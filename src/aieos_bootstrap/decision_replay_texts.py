"""The local replay of the saved texts of a logged decision.acceptance record (task TASK-260; DEF-0137 point (1);
decisions D-9733 to D-9735). The INV-010 replay in CI (decision_replay) recomputes an acceptance decision from the log, the
repository and a manifest record, but it cannot repeat the refusals of ``aieos evaluate`` that need the saved CI data or the
reviews text, because those texts are not in git (the log holds only their SHA-256; the saved texts hold GitHub URLs, which
the SEC-002 step refuses in pushed commits). This module repeats them outside CI, where the texts are kept.

``check_texts(repo, log_bytes, index, governor_pin, checked_commit, read, ci_text, reviews_text=None)`` returns a list of
findings (str); an empty list means that none of the checks named here found a difference between the saved texts and the
records that the log holds (the limits below say what is not checked). It never raises. It makes no network request and writes
nothing. It first runs the same preparation as the CI replay (decision_replay._prepare_acceptance: the log checks, the governor
gate, the contract, the sources, the inputs and the manifest check), so a finding of that step is returned as it is. Then, for
the task of the line and the log before it: (1) the CI data is read by the command's own step (evaluate_command._ci, so
read_ci_data and its refusals); the pin that the saved run logs print (evaluation_sources.pinned_governor, which refuses a log
without a pin line) must equal the governor pin; (2) the manifests that the CI replay accepts for the evaluated commit
(decision_replay._matched_manifests) are filtered to those whose files list, names and SHA-256, equals that of the saved files,
none left being a finding; among those left the manifest is the first, in log order, whose reviews_sha256 is that of the reviews
text (absent when no text is given), else the first of them, and step (4) then gives its own finding for the reviews text;
(3) the inputs are made by eval_inputs.eval_inputs from those runs and the log's payloads, with the recorder of the first of the
filtered manifest records in log order (else of the first that the CI replay accepts, else of the acceptance record; one that is
not a non-empty str is passed over; step (4) uses the same recorder), with no
refusal and no CI record that the log does not hold (so ci_evidence and the record-id guard are repeated), and the CI mapping
that they give must equal the manifest's ci; (4) the reviews text, given or not, must match the manifest's reviews_sha256, and
its review records (the command's own _reviews, so read_reviews) must all be in the log (the command's own _fresh). No clock is
read: the readers take no time.

``main(argv, stdin=None, read=None, out=print)`` is the entry for the decision agent's machine, not for CI:
``python -B -P -m aieos_bootstrap.decision_replay_texts <repo> --governor-pin <sha256> --event-id <id> [--reviews <path>]
[<accepted engine sha256> ...]`` with the saved CI data on standard input (as ``aieos evaluate`` reads it, under the same cap)
and the reviews file read as it reads it, under the same cap. The entry must run with -B -P (erratum E1.7 of decision_replay.py):
a guard before the module's other imports exits 1 when it runs as __main__ without -P; it only detects a missing -P, so the
defence is the invocation, from a fresh checkout. The entry finds the one decision.acceptance line of the tracked event logs at
HEAD whose event_id is the one given, checks the tracked event logs as the CI entry does (records.check_log and the canonical
form of every line; it stops at the first file with a finding, so a pass means that every one of them was checked), applies the
same engine gate as the CI entry (the engine's SHA-256 at HEAD must be an accepted one; the
engine is not loaded through the watched load of the CI entry), and prints the findings of the check as FAIL lines, or
"TEXTS OK". It also prints FAIL lines for usage, for arguments and for the earlier steps, and after the check its LIMIT lines.
It exits 0 only with no finding.

Limits: the texts are the caller's, trusted as far as their SHA-256 equal the log's; the module runs from the tree under check
(GOV-003 is not met by it; DEF-0110); it does not repeat the re-fetch of CI runs (a network use, DM A73); the engine is not
loaded through the watched load; a decision.acceptance record is accepted by the decision agent's own judgement and not by
this check."""
import sys


def _safe_path_ok(flags):
    """Whether the interpreter flags show the -P option (safe_path, Python 3.11 and later); False when the flag does not exist."""
    return bool(getattr(flags, 'safe_path', False))


# erratum E1.7 (decision D-6333), as in decision_replay.py: a guard placed before this module's other imports. It detects a run
# without -P only; the defence is the invocation, from a fresh checkout.
if __name__ == '__main__' and not _safe_path_ok(sys.flags):
    print('FAIL: this entry must be run with -P (and -B), as erratum E1.7 sets: the current directory must not be on the import path')
    sys.exit(1)

import json
import os
import pathlib

import aieos_bootstrap
from aieos_bootstrap import base_files
from aieos_bootstrap import decision_replay
from aieos_bootstrap import gitread
from aieos_bootstrap import records

STDIN_CAP = 67108864
REVIEWS_CAP = 1048576
EVENT_FLAG = '--event-id'
REVIEWS_FLAG = '--reviews'
LIMITS = (
    'the saved texts are the caller\'s and are trusted as far as their SHA-256 equal the manifest\'s; the check runs from the tree under check (GOV-003 is not met by it); the re-fetch of CI runs is not repeated; the engine is not loaded through the watched load',
)


def _holding(matched, files, canon, parse):
    """(payload, manifest) for each payload of matched, in log order, whose manifest's files list equals that of the saved files."""
    held = []
    for item in matched:
        parsed = parse(item['basis'][0])
        if not parsed['findings'] and isinstance(parsed['value'], dict) and canon(parsed['value'].get('files')) == canon(files):
            held.append((item, parsed['value']))
    return held


def _recorder_of(matched, files, default, canon, parse):
    """The recorder that the remade records take: that of the first payload of matched, in log order, whose files are the saved
    ones; else that of the first payload of matched; else default (the acceptance payload's). A recorder that is not a non-empty
    str is passed over."""
    for item in [payload for payload, _ in _holding(matched, files, canon, parse)] + list(matched):
        name = item.get('recorder')
        if isinstance(name, str) and name:
            return name
    return default


def _manifest_of(matched, files, wanted, canon, parse):
    """The manifest to check among the payloads that the CI replay accepts (decision_replay._matched_manifests), or None: those
    whose files hold the SHA-256 of the saved files; among them the first, in log order, whose reviews_sha256 is the wanted one,
    else the first (the reviews check then gives its own finding)."""
    held = [value for _, value in _holding(matched, files, canon, parse)]
    for one in held:
        if one.get('reviews_sha256') == wanted:
            return one
    return held[0] if held else None


def check_texts(repo, log_bytes, index, governor_pin, checked_commit, read, ci_text, reviews_text=None):
    """The findings of the check of the saved texts against one logged decision.acceptance line; empty is a pass."""
    prepared = decision_replay._prepare_acceptance(repo, log_bytes, index, governor_pin, checked_commit, read)
    if isinstance(prepared, list):
        return prepared
    try:
        from aieos_bootstrap import ci_evidence, eval_inputs, evaluate_command, evaluation, evaluation_intake, evaluation_sources
        canon = decision_replay._canon
        task_id, commit, sha = prepared['task_id'], prepared['commit'], prepared['sha']
        cut_log, loaded = prepared['cut_log'], prepared['loaded']
        payloads = evaluation._task_events(lambda _root: cut_log, repo, task_id)[5]
        findings = []
        runs, files = evaluate_command._ci(ci_text, task_id, commit)
        pinned = evaluation_sources.pinned_governor([run['log'] for run in runs])
        if pinned['value'] is None:
            findings.append('texts: pin: %s' % pinned['findings'][0]['detail'])
        elif pinned['value'] != governor_pin:
            findings.append('texts: the pin that the saved run logs print differs from the governor pin')
        matched = decision_replay._matched_manifests(prepared['lines'], index, task_id, commit, prepared['policy_ref'], sha,
                                                     loaded['provenance'], governor_pin, evaluation_sources.parse_json,
                                                     evaluation_intake.manifest, ci_evidence, evaluate_command._event_id)
        recorder = _recorder_of(matched, files, prepared['payload'].get('recorder'), canon, evaluation_sources.parse_json)
        made = eval_inputs.eval_inputs(task_id, commit, prepared['policy_ref'], prepared['contract'], sha,
                                       loaded['changed_paths'], runs, loaded['sources'], payloads, recorder)
        if made['refusal'] is not None:
            findings.append('texts: inputs: %s: %s' % (made['refusal']['reason'], made['refusal']['detail']))
            return findings
        given = None if reviews_text is None else evaluate_command._reviews(reviews_text, task_id, commit, made, recorder)
        held = _manifest_of(matched, files, None if given is None else given['sha256'], canon, evaluation_sources.parse_json)
        if held is None:
            findings.append('texts: no manifest record of the log that the CI replay accepts holds the SHA-256 of the saved CI files')
            return findings
        if made['ci_records']:
            findings.append('texts: %d CI record(s) that the saved texts give are not in the log' % len(made['ci_records']))
        if canon(made['evidence']['ci']) != canon(held.get('ci')):
            findings.append('texts: the CI mapping that the saved texts give differs from the manifest\'s ci')
        wanted = held.get('reviews_sha256')
        if given is None:
            if wanted is not None:
                findings.append('texts: the manifest names a reviews text and none was given')
        else:
            if given['sha256'] != wanted:
                findings.append('texts: the SHA-256 of the reviews text differs from the manifest\'s reviews_sha256')
            if evaluate_command._fresh(given['records'], payloads):
                findings.append('texts: a review record that the reviews text gives is not in the log')
        return findings
    except Exception as exc:  # every refusal of a called function and every exception is a finding
        told = getattr(exc, 'findings', None)
        told = [f for f in told if isinstance(f, str)] if isinstance(told, list) else []
        return told or ['texts: the check raised %s' % type(exc).__name__]


def _flag_value(args, flag):
    """(the value, the other arguments) or (None, None) when the flag is not given exactly once with a value."""
    if args.count(flag) != 1:
        return None, None
    at = args.index(flag)
    if at + 1 >= len(args):
        return None, None
    return args[at + 1], args[:at] + args[at + 2:]


def _read_stdin(stdin):
    data = stdin.buffer.read(STDIN_CAP + 1)
    if type(data) is not bytes or len(data) > STDIN_CAP:
        return None
    return bytes.decode(data, 'utf-8')


def _main(argv, stdin, read, out):
    read = read if read is not None else gitread.run
    args = list(argv)
    if not args:
        out('FAIL: usage: decision_replay_texts <repo> --governor-pin <sha256> --event-id <id> [--reviews <path>] [<accepted engine sha256> ...]')
        return 1
    repo, rest = args[0], args[1:]
    pin, rest = _flag_value(rest, decision_replay.GOVERNOR_FLAG)
    event_id, rest = (None, None) if rest is None else _flag_value(rest, EVENT_FLAG)
    if pin is None or event_id is None or decision_replay._HEX64.fullmatch(pin) is None:
        out('FAIL: %s <64 lowercase hex characters> and %s <id> are each given once' % (decision_replay.GOVERNOR_FLAG, EVENT_FLAG))
        return 1
    reviews_path = None
    if REVIEWS_FLAG in rest:
        reviews_path, rest = _flag_value(rest, REVIEWS_FLAG)
        if reviews_path is None:
            out('FAIL: %s is given once, followed by a path' % REVIEWS_FLAG)
            return 1
    if [p for p in rest if decision_replay._HEX64.fullmatch(p) is None]:
        out('FAIL: an accepted engine argument is not 64 lowercase hex characters')
        return 1
    try:
        ci_text = _read_stdin(stdin)
    except Exception:
        ci_text = None
    if ci_text is None:
        out('FAIL: standard input gave no UTF-8 bytes within the cap')
        return 1
    reviews_text = None
    if reviews_path is not None:
        try:
            data = pathlib.Path(reviews_path).read_bytes()
            reviews_text = bytes.decode(data, 'utf-8') if type(data) is bytes and len(data) <= REVIEWS_CAP else None
        except Exception:
            reviews_text = None
        if reviews_text is None:
            out('FAIL: the reviews file gave no UTF-8 bytes within the cap')
            return 1
    why = gitread.form_error(repo, ['rev-parse', '--verify', '--end-of-options', 'HEAD'], decision_replay.TIMEOUT)
    if why is not None:
        out('FAIL: %s' % why)
        return 1
    engine_file = os.path.join(os.path.dirname(os.path.abspath(aieos_bootstrap.__file__)), 'resume_check.py')
    if not decision_replay.engine_file_matches(engine_file, repo):
        out('FAIL: the engine file is not the repository\'s %s' % decision_replay.ENGINE_PATH)
        return 1
    head, found = decision_replay._tree_findings(repo, read)
    if found:
        for finding in found:
            out('FAIL: %s' % finding)
        return 1
    at_head, why = decision_replay._default_engine_text(repo, head, read)
    if why is not None:
        out('FAIL: engine at the checked commit: %s' % decision_replay._cut('; '.join(why)))
        return 1
    if decision_replay._sha(at_head) not in rest:
        out('FAIL: engine: the engine at the checked commit is not an accepted engine (%d accepted)' % len(rest))
        return 1
    paths, found = base_files.list_paths(repo, head, '', read)
    if found is not None:
        for finding in found:
            out('FAIL: tree listing: %s' % decision_replay._cut(finding))
        return 1
    matches = []
    for path in [p for p in paths if p == decision_replay.EVENTS_NAME or p.endswith('/' + decision_replay.EVENTS_NAME)]:
        got, found = base_files.read_file(repo, head, path, read)
        if found is not None:
            out('FAIL: %s: %s' % (decision_replay._safe(path), decision_replay._cut('; '.join(found))))
            return 1
        log_bytes = got['text'].encode('utf-8')
        report = records.check_log(log_bytes)
        problems = ['%s: log: line %s: %s' % (decision_replay._safe(path), n, decision_replay._cut(f)) for n, f in report.findings()]
        problems += ['%s: %s' % (decision_replay._safe(path), f) for f in decision_replay._form_findings(log_bytes, report)]
        if problems:
            for problem in problems:
                out('FAIL: %s' % problem)
            return 1
        for number, line in enumerate(log_bytes.split(b'\n')):
            try:
                event = json.loads(line.decode('utf-8'))
            except (ValueError, UnicodeDecodeError, RecursionError):
                continue
            if isinstance(event, dict) and event.get('type') == decision_replay.ACCEPTANCE and event.get('event_id') == event_id:
                matches.append((log_bytes, number))
    if len(matches) != 1:
        out('FAIL: %d decision.acceptance lines have the event id %s (exactly one is wanted)' % (len(matches), decision_replay._safe(event_id)))
        return 1
    log_bytes, index = matches[0]
    findings = check_texts(repo, log_bytes, index, pin, head, read, ci_text, reviews_text)
    for finding in findings:
        out('FAIL: %s' % decision_replay._safe(decision_replay._cut(finding)))
    for limit in LIMITS:
        out('LIMIT: %s' % limit)
    if findings:
        return 1
    out('TEXTS OK %s' % decision_replay._safe(event_id))
    return 0


def main(argv, stdin=None, read=None, out=print):
    """The entry: 0 only when the saved texts agree with the one decision.acceptance line named by --event-id."""
    try:
        return _main(argv, sys.stdin if stdin is None else stdin, read, out)
    except Exception as exc:  # the entry never raises: an exception is a failure
        try:
            out('FAIL: the entry stopped: %s' % type(exc).__name__)
        except Exception:
            return 1
        return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
