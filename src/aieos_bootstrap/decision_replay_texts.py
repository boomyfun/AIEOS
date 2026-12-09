"""The local replay of the saved texts of a logged decision.acceptance record (task TASK-260; DEF-0137 point (1);
decisions D-9733 to D-9735). The INV-010 replay in CI (decision_replay) recomputes an acceptance decision from the log, the
repository and a manifest record, but it cannot repeat the refusals of ``aieos evaluate`` that need the saved CI data or the
reviews text, because those texts are not in git (the log holds only their SHA-256; the saved texts hold GitHub URLs, which
the SEC-002 step refuses in pushed commits). This module repeats them outside CI, where the texts are kept.

``check_texts(repo, log_bytes, index, governor_pin, checked_commit, read, ci_text, reviews_text=None)`` returns a list of
findings (str); an empty list means that the saved texts agree with the records that the log holds. It never raises. It makes
no network request and writes nothing. It first runs the same preparation as the CI replay (decision_replay._prepare_acceptance:
the log checks, the governor gate, the contract, the sources, the inputs and the manifest check), so a finding of that step is
returned as it is. Then, for the task of the line and the log before it: (1) the CI data is read by the command's own step
(evaluate_command._ci, so read_ci_data and its refusals) and the SHA-256 of its files must equal the manifest's files; (2) the
inputs are made by eval_inputs.eval_inputs from those runs and the log's payloads, with no refusal and no CI record that the log
does not hold (so ci_evidence and the record-id guard are repeated), and the CI mapping that they give must equal the
manifest's ci; (3) the reviews text, given or not, must match the manifest's reviews_sha256, and its review records (the
command's own _reviews, so read_reviews) must all be in the log (the command's own _fresh). No clock is read: the readers take
no time.

``main(argv, stdin=None, read=None, out=print)`` is the entry for the decision agent's machine, not for CI:
``python -m aieos_bootstrap.decision_replay_texts <repo> --governor-pin <sha256> --event-id <id> [--reviews <path>]
[<accepted engine sha256> ...]`` with the saved CI data on standard input (as ``aieos evaluate`` reads it, under the same cap)
and the reviews file read as it reads it, under the same cap. It finds the one decision.acceptance line of the tracked
event logs at HEAD whose event_id is the one given, applies the same engine gate as the CI entry (the engine's SHA-256 at HEAD
must be an accepted one; the engine is not loaded through the watched load of the CI entry), and prints the findings or
"TEXTS OK". It exits 0 only with no finding.

Limits: the texts are the caller's, trusted as far as their SHA-256 equal the log's; the module runs from the tree under check
(GOV-003 is not met by it; DEF-0110); it does not repeat the re-fetch of CI runs (a network use, DM A73); the engine is not
loaded through the watched load; a decision.acceptance record is accepted by the decision agent's own judgement and not by
this check."""
import json
import os
import pathlib
import sys

import aieos_bootstrap
from aieos_bootstrap import base_files
from aieos_bootstrap import decision_replay
from aieos_bootstrap import gitread

STDIN_CAP = 67108864
REVIEWS_CAP = 1048576
EVENT_FLAG = '--event-id'
REVIEWS_FLAG = '--reviews'
LIMITS = (
    'the saved texts are the caller\'s and are trusted as far as their SHA-256 equal the manifest\'s; the check runs from the tree under check (GOV-003 is not met by it); the re-fetch of CI runs is not repeated; the engine is not loaded through the watched load',
)


def _manifest_of(payloads, commit, parse):
    """The one parsed manifest of the task's payloads for the commit, or None."""
    found = []
    for item in payloads:
        basis = item.get('basis')
        if (item.get('evidence_type') == 'evaluation_manifest' and item.get('commit') == commit
                and isinstance(basis, list) and len(basis) == 1 and isinstance(basis[0], str)):
            parsed = parse(basis[0])
            if not parsed['findings'] and isinstance(parsed['value'], dict):
                found.append(parsed['value'])
    return found[0] if len(found) == 1 else None


def check_texts(repo, log_bytes, index, governor_pin, checked_commit, read, ci_text, reviews_text=None):
    """The findings of the check of the saved texts against one logged decision.acceptance line; empty is a pass."""
    prepared = decision_replay._prepare_acceptance(repo, log_bytes, index, governor_pin, checked_commit, read)
    if isinstance(prepared, list):
        return prepared
    try:
        from aieos_bootstrap import eval_inputs, evaluate_command, evaluation, evaluation_sources
        canon = decision_replay._canon
        task_id, commit, sha = prepared['task_id'], prepared['commit'], prepared['sha']
        cut_log, loaded = prepared['cut_log'], prepared['loaded']
        recorder = prepared['payload'].get('recorder')
        payloads = evaluation._task_events(lambda _root: cut_log, repo, task_id)[5]
        held = _manifest_of(payloads, commit, evaluation_sources.parse_json)
        if held is None:
            return ['texts: the log does not hold exactly one readable manifest record for the evaluated commit']
        findings = []
        runs, files = evaluate_command._ci(ci_text, task_id, commit)
        if canon(files) != canon(held.get('files')):
            findings.append('texts: the SHA-256 of the saved CI files differ from the manifest\'s files')
        made = eval_inputs.eval_inputs(task_id, commit, prepared['policy_ref'], prepared['contract'], sha,
                                       loaded['changed_paths'], runs, loaded['sources'], payloads, recorder)
        if made['refusal'] is not None:
            findings.append('texts: inputs: %s: %s' % (made['refusal']['reason'], made['refusal']['detail']))
            return findings
        if made['ci_records']:
            findings.append('texts: %d CI record(s) that the saved texts give are not in the log' % len(made['ci_records']))
        if canon(made['evidence']['ci']) != canon(held.get('ci')):
            findings.append('texts: the CI mapping that the saved texts give differs from the manifest\'s ci')
        wanted = held.get('reviews_sha256')
        if reviews_text is None:
            if wanted is not None:
                findings.append('texts: the manifest names a reviews text and none was given')
        else:
            given = evaluate_command._reviews(reviews_text, task_id, commit, made, recorder)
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
        out('usage: decision_replay_texts <repo> --governor-pin <sha256> --event-id <id> [--reviews <path>] [<accepted engine sha256> ...]')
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
