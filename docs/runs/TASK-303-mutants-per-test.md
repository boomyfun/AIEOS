# The TASK-303 mutants, each run against one test named before the run (DEF-0238, point (12))

- Task: TASK-324. The run was released by the decision agent (A41, A51), D-11264 and D-11265, and ruled to count by D-11266.
- Run on 2026-12-22 (session a8e50aac) in a scratch clone of this repository at commit ac2f013de464cf4ab904333ccb0433a2da90e30e.
- Same-lineage evidence: the worker session ran it and the decision agent named the tests. It is not an independent check, and its effect is advisory.

## How it was run
- The test for each mutant was named before the run (D-11264): for m7 from its own run at TASK-313, for t303-m12 from DEF-0232 point (6), and for each other mutant from the runs per class or module at TASK-313.
- Each test ran alone, in its own process, with src, tests/unit and tests/integration on the import path: first with no mutant, then once for each mutant named for it.
- Each mutant replaces one text that occurs exactly once in its file. The file was restored after each case, and the clone was clean at the end.
- Slices of at most 110 seconds used: 1.
- The mutants are those of TASK-303 as rebuilt at TASK-313 (docs/runs/TASK-313-acceptance.md). The old text of t303-m15 is gone since TASK-308, so TASK-313's mutant m7 ran in its place.

## Result
- With no mutant: 23 of 23 tests passed.
- With its mutant: 26 of 26 mutants were killed by the test named for them.
- Killed by an ERROR and not by an assertion: t303-m06 (TypeError), t303-m08 (ImportError). Every other kill is by an assertion.

## What this does not show
- That no other test kills one of these mutants, or that these tests find other faults.
- For the kills by an ERROR, that the test's own assertion would fail.
- Anything about a commit other than the one named above, or about t303-m15 itself.

## The mutants
The old and new texts are JSON strings, so that every space and line end is exact. The last exception line of the test output is cut at 200 characters.

### t303-m01
- File: src/aieos_bootstrap/decision_replay.py
- Test: test_decision_replay_historical.TheRecordPath.test_the_copy_of_the_value_replays_the_record_when_the_checked_engine_differs
- Result: KILLED-FAIL

Last exception line:

    AssertionError: Lists differ: ['replay: a step raised AssertionError'] != []

Old text (JSON string):

    "eng = hist if hist is not None else engine"

New text (JSON string):

    "eng = engine"

### t303-m02
- File: src/aieos_bootstrap/decision_replay.py
- Test: test_decision_replay_historical.TheStartGate.test_a_watched_gate_loads_the_copy_through_the_watched_load
- Result: KILLED-FAIL

Last exception line:

    AssertionError: Tuples differ: ({'b03c0b8a1caaa77c2974da0b512bd38e1f330b5d[319 chars], []) != ({}, ['MARK'])

Old text (JSON string):

    "        if watch:\n            mod, why = _load_watched_copy"

New text (JSON string):

    "        if False:\n            mod, why = _load_watched_copy"

### t303-m03
- File: src/aieos_bootstrap/decision_replay.py
- Test: test_decision_replay_historical.TheStartGate.test_the_entry_passes_watch_to_the_gate
- Result: KILLED-FAIL

Last exception line:

    AssertionError: False is not True

Old text (JSON string):

    "_historical_gate(repo, head, historical, read, watch)"

New text (JSON string):

    "_historical_gate(repo, head, historical, read, False)"

### t303-m04
- File: src/aieos_bootstrap/decision_replay.py
- Test: test_decision_replay_historical.TheRecordPath.test_the_historical_path_needs_no_accepted_engine
- Result: KILLED-FAIL

Last exception line:

    AssertionError: Lists differ: ["engine: the record's code_sha256 is not an accepted engine (0 accepted)"] != []

Old text (JSON string):

    "if hist is None and rec['code_sha256'] not in accepted_engines:"

New text (JSON string):

    "if rec['code_sha256'] not in accepted_engines:"

### t303-m05
- File: src/aieos_bootstrap/decision_replay.py
- Test: test_decision_replay_historical.TheRecordPath.test_a_checked_commit_that_is_not_a_commit_id_keeps_the_record_off_the_historical_path
- Result: KILLED-FAIL

Last exception line:

    AssertionError: Lists differ: ['replay: a step raised AttributeError'] != ["engine: the record's code_sha256 is not [77 chars] id']

Old text (JSON string):

    "and checked_ok and why_tree is None and"

New text (JSON string):

    "and why_tree is None and"

### t303-m06
- File: src/aieos_bootstrap/decision_replay.py
- Test: test_decision_replay_historical.TheStartGate.test_a_copy_missing_at_the_checked_commit_is_a_finding
- Result: KILLED-ERROR

Last exception line:

    TypeError: 'NoneType' object is not subscriptable

Old text (JSON string):

    "got, why = base_files.read_file(repo, head, rel, read)\n        if why is not None:"

New text (JSON string):

    "got, why = base_files.read_file(repo, head, rel, read)\n        if False:"

### t303-m07
- File: src/aieos_bootstrap/decision_replay.py
- Test: test_decision_replay_historical.TheWatch.test_a_copy_path_that_is_not_a_file_is_refused
- Result: KILLED-FAIL

Last exception line:

    AssertionError: 'hist[19 chars]copy was loaded without its bytes being compiled and checked' != 'hist[19 chars]copy path is not a file, so cached bytecode ca[13 chars]side'

Old text (JSON string):

    "if not os.path.isfile(copy_file):"

New text (JSON string):

    "if False:"

### t303-m08
- File: src/aieos_bootstrap/decision_replay.py
- Test: test_decision_replay_historical.TheWatch.test_an_import_error_of_the_load_is_a_finding
- Result: KILLED-ERROR

Last exception line:

    ImportError: no copy

Old text (JSON string):

    "    except Exception as exc:  # a refused compile, or any failure of the load\n        return None, 'historical"

New text (JSON string):

    "    except RuntimeError as exc:\n        return None, 'historical"

### t303-m09
- File: src/aieos_bootstrap/decision_replay.py
- Test: test_decision_replay_historical.TheTable.test_each_value_of_the_table_loads_its_own_copy
- Result: KILLED-FAIL

Last exception line:

    AssertionError: 'aieos_bootstrap' != 'aieos_bootstrap.engines.e_b03c0b8a1caaa77c2974da0b512bd3[30 chars]2e76'

Old text (JSON string):

    "    'b03c0b8a1caaa77c2974da0b512bd38e1f330b5d08dda1bbd85427944eee2e76': _historical_copy_b03c0b8a1caaa77c2974da0b512bd38e1f330b5d08dda1bbd85427944eee2e76,\n}"

New text (JSON string):

    "    'b03c0b8a1caaa77c2974da0b512bd38e1f330b5d08dda1bbd85427944eee2e76': lambda: aieos_bootstrap,\n}"

### t303-m10
- File: src/aieos_bootstrap/decision_replay.py
- Test: test_decision_replay.MainTests.test_arguments
- Result: KILLED-FAIL

Last exception line:

    AssertionError: Tuples differ: (1, [[53 chars]6>] [<accepted engine sha256> ...]']) != (1, [[53 chars]6>] [--historical-engine <sha256>] ... [<accep[21 chars].]'])

Old text (JSON string):

    "out('usage: decision_replay <repo> [%s <sha256>] [%s <sha256>] ... [<accepted engine sha256> ...]' % (GOVERNOR_FLAG, HISTORICAL_FLAG))"

New text (JSON string):

    "out('usage: decision_replay <repo> [%s <sha256>] [<accepted engine sha256> ...]' % GOVERNOR_FLAG)"

### t303-m11
- File: src/aieos_bootstrap/startup.py
- Test: test_startup.TASK300Watermark.test_the_log_is_adopted_once_before_any_append_of_this_start
- Result: KILLED-FAIL

Last exception line:

    AssertionError: Tuples differ: ('recovered', 2, [b'']) != ('recovered', 1, [b''])

Old text (JSON string):

    "adopted = set_mark(root, given)"

New text (JSON string):

    "append(root, 'record.added', {}, 'm11', now, recorder)\n            adopted = set_mark(root, given)"

### t303-m12
- File: src/aieos_bootstrap/recovery.py
- Test: test_recovery.StepTwoAgreementTest.test_an_event_with_another_token_than_the_trailer_is_reported
- Result: KILLED-FAIL

Last exception line:

    AssertionError: Lists differ: [] != [('task.submitted', 'TASK-009', 'appended')]

Old text (JSON string):

    "task_id, fencing_token=trailer['fence'], lease=lease):"

New text (JSON string):

    "task_id, fencing_token=dict(trailer['fence'], counter=trailer['fence']['counter'] + 1), lease=lease):"

### t303-m13
- File: src/aieos_bootstrap/writer.py
- Test: test_writer_files.TASK300WatermarkFiles.test_a_line_without_its_row_stays_past_the_watermark
- Result: KILLED-FAIL

Last exception line:

    AssertionError: Tuples differ: ('recovered', None) != ('refused', 'log')

Old text (JSON string):

    "return len(log) >= mark['length'] and hashlib.sha256(log[:mark['length']]).hexdigest() == mark['sha256']"

New text (JSON string):

    "return True"

### t303-m14
- File: src/aieos_bootstrap/recovery.py
- Test: test_recovery.StepOneTest.test_a_line_appended_in_this_start_counts_its_pair_as_used
- Result: KILLED-FAIL

Last exception line:

    AssertionError: Lists differ: [('ta[20 chars]-009', 'appended'), ('task.submitted', 'TASK-009', 'appended')] != [('ta[20 chars]-009', 'appended'), ('record.added', 'TASK-009', 'appended')]

Old text (JSON string):

    "                used.add((task_id, token))\n"

New text (JSON string):

    "                pass\n"

### m7
- File: src/aieos_bootstrap/startup.py
- Test: test_startup.TASK300Watermark.test_rows_out_of_form_are_named_in_the_finding
- Result: KILLED-FAIL

Last exception line:

    AssertionError: 'stor[48 chars] the commits, the log, the leases, the recover[107 chars]ngs)' != 'stor[48 chars] the log, the commits, the leases, the recover[107 chars]ngs)'

Old text (JSON string):

    "'store: reconcile raised %s (in its checks of the log, the commits, '"

New text (JSON string):

    "'store: reconcile raised %s (in its checks of the commits, the log, '"

### t303-m16
- File: src/aieos_bootstrap/launcher.py
- Test: test_launcher.TASK302Recovery.test_findings_that_are_not_a_list_give_no_line_and_no_refusal
- Result: KILLED-FAIL

Last exception line:

    AssertionError: 'recover' == 'recover' : ["recover: result 'recovered', reason None"]

Old text (JSON string):

    "if recovered.get('result') != 'recovered':"

New text (JSON string):

    "if recovered.get('result') != 'recovered' or not isinstance(recovered.get('findings'), list):"

### t303-m17
- File: src/aieos_bootstrap/launcher.py
- Test: test_launcher.TASK302Recovery.test_a_recovery_that_does_not_recover_is_refused_with_no_expiry_and_no_session
- Result: KILLED-FAIL

Last exception line:

    AssertionError: Lists differ: [('held', ('C:\\Users\\Admin\\AppData\\Loc[87 chars] {})] != []

Old text (JSON string):

    "            return _result('refused', 'recover', found + _recover_lines(recovered), head_commit=head, gone=gone)"

New text (JSON string):

    "            held(root, 'TASK-1')\n            return _result('refused', 'recover', found + _recover_lines(recovered), head_commit=head, gone=gone)"

### t303-m18
- File: src/aieos_bootstrap/launcher.py
- Test: test_launcher.TASK302Recovery.test_a_recovery_that_does_not_recover_is_refused_with_no_expiry_and_no_session
- Result: KILLED-FAIL

Last exception line:

    AssertionError: Lists differ: [('append', ('C:\\Users\\Admin\\AppData\\L[201 chars] {})] != []

Old text (JSON string):

    "            return _result('refused', 'recover', found + _recover_lines(recovered), head_commit=head, gone=gone)"

New text (JSON string):

    "            append(root, 'record.added', {}, 'm18', now, recorder)\n            return _result('refused', 'recover', found + _recover_lines(recovered), head_commit=head, gone=gone)"

### t303-m19
- File: src/aieos_bootstrap/launcher.py
- Test: test_launcher.TASK302Recovery.test_a_recovery_that_does_not_recover_is_refused_with_no_expiry_and_no_session
- Result: KILLED-FAIL

Last exception line:

    AssertionError: Lists differ: [('release', ('C:\\Users\\Admin\\AppData\\[94 chars] {})] != []

Old text (JSON string):

    "            return _result('refused', 'recover', found + _recover_lines(recovered), head_commit=head, gone=gone)"

New text (JSON string):

    "            release(root, 'TASK-1', {})\n            return _result('refused', 'recover', found + _recover_lines(recovered), head_commit=head, gone=gone)"

### t303-m20
- File: src/aieos_bootstrap/launcher.py
- Test: test_launcher.TASK302Recovery.test_a_recovery_that_does_not_recover_is_refused_with_no_expiry_and_no_session
- Result: KILLED-FAIL

Last exception line:

    AssertionError: Lists differ: [('end_session', ('C:\\Users\\Admin\\AppDa[159 chars] {})] != []

Old text (JSON string):

    "            return _result('refused', 'recover', found + _recover_lines(recovered), head_commit=head, gone=gone)"

New text (JSON string):

    "            end_session(root, 's', now)\n            return _result('refused', 'recover', found + _recover_lines(recovered), head_commit=head, gone=gone)"

### t303-m21
- File: src/aieos_bootstrap/decision_replay.py
- Test: test_decision_replay_historical.TheFlagForm.test_the_hex_edge_cases_are_refused
- Result: KILLED-FAIL

Last exception line:

    AssertionError: Tuples differ: (1, [[22 chars]gine B03C0B8A1CAAA77C2974DA0B512BD38E1F330B5D0[59 chars]le']) != (1, [[22 chars]gine is followed by 64 lowercase hex characters'])

Old text (JSON string):

    "_HEX64 = re.compile(r'[0-9a-f]{64}')"

New text (JSON string):

    "_HEX64 = re.compile(r'[0-9a-fA-F]{64}')"

### t303-m22
- File: src/aieos_bootstrap/decision_replay.py
- Test: test_decision_replay_historical.TheRecordPath.test_without_a_checked_commit_the_head_read_gives_it
- Result: KILLED-FAIL

Last exception line:

    AssertionError: Lists differ: ['engine: the checked commit is not a commit id'] != []

Old text (JSON string):

    "checked_commit = out.decode('ascii', 'replace').strip() if isinstance(out, bytes) else None"

New text (JSON string):

    "checked_commit = None"

### t303-m23
- File: src/aieos_bootstrap/decision_replay.py
- Test: test_decision_replay_historical.TheRecordPath.test_a_refused_read_at_the_checked_commit_keeps_the_record_off_the_historical_path
- Result: KILLED-FAIL

Last exception line:

    AssertionError: Lists differ: ['replay: a step raised AttributeError'] != ["engine: the record's code_sha256 is not [69 chars]sed']

Old text (JSON string):

    "and why_tree is None and"

New text (JSON string):

    "and"

### t303-m24
- File: src/aieos_bootstrap/startup.py
- Test: test_writer_files.TASK300WatermarkFiles.test_a_start_with_no_store_releases_no_lease_of_a_submission
- Result: KILLED-FAIL

Last exception line:

    AssertionError: Lists differ: ['ste[69 chars]mark', "store: the release of TASK-009 gave 'r[34 chars]iry"] != ['ste[69 chars]mark']

Old text (JSON string):

    "held = leases(root)\n        if isinstance(held, list):"

New text (JSON string):

    "held = leases(root) or [{'task_id': 'TASK-009', 'fencing_token': {'epoch': 'store-1', 'counter': 3},\n                                 'expires_at': now}]\n        if isinstance(held, list):"

### t303-m25
- File: src/aieos_bootstrap/writer.py
- Test: test_writer_files.TASK300WatermarkFiles.test_read_watermark_raises_on_a_root_that_is_no_string_and_on_a_file_that_is_no_database
- Result: KILLED-FAIL

Last exception line:

    AssertionError: TypeError not raised

Old text (JSON string):

    "raise TypeError('the root is given as a non-empty string')\n    path = store_path(root)\n    return path if os.path.isdir(root)"

New text (JSON string):

    "pass\n    path = store_path(root)\n    return path if os.path.isdir(root)"

### t303-m26
- File: src/aieos_bootstrap/startup.py
- Test: test_writer_files.TASK303RealStoreAtStart.test_start_recovers_over_a_real_store
- Result: KILLED-FAIL

Last exception line:

    AssertionError: 'recover: expired 1: TASK-088' not found in ['recover: step 0: the store held no watermark; the present log is adopted as the watermark, with 0 task.submitted lines, which are not veri

Old text (JSON string):

    "out['expired'] = list(expire(root, now))"

New text (JSON string):

    "out['expired'] = []"

## Pins (scratch files of the session; SHA-256)
- The mutant table, mut313.py: 663ede85d525db2f543a798aec1287dcf9864e639213d7c0660876a8f8f09b56
- The list of tests, named324.txt: 6578182da7f297b7f158c4775f535a90e11bd8ee0b08fc27317bf474e0b62c96
- The runner of one test, run_names.py: ae31c0ccffa92349276242739b516e1320039fd1c8d1056205c877af8dcbd4d0
- The run script, mut324.py: b3b51766985244c5b60ca591de65b069a80faaf208229dc9f0035cc49e287575
- The whole output, mut324_out.txt: 5584a246b8356fd983305431a641ec1d8f1ecbd65d099717efbd9e5211b43530
- The script that filled this file, ev324b.py: 9179f7e092f072bb189c512709f605b9d1b886bdeee22a8151c23ad315d53878
