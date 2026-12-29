# Specifications of INT-022

Status: proposals. Nothing here is approved, and nothing is built. Each specification traces to REQ-001
(`docs/proposals/INT-022-requirement.md`). The line format and the exit codes are those of assumptions A1 to A11 there.

## Checking the file

```yaml
id: SPEC-001.1
version: v1
title: Read the file and check every line
traces_to: [REQ-001]
```

Acceptance criteria:

- **AC1.** A line with a real day, a non-empty purpose and a valid amount is accepted.
  In: a file with `2026-03-05; food; 12.50`. Out: no fault is reported for line 1.
- **AC2.** A line whose amount is not a valid amount is reported by its number, with the reason, and the lines after it are still checked.
  In: line 1 `2026-03-05; food; 12.50`, line 2 `2026-03-06; bus; twelve`, line 3 `2026-03-07; bus; 1.234`.
  Out: `line 2: the amount is not a valid amount` and `line 3: the amount is not a valid amount`, exit code 1.
- **AC3.** A line whose day is not a real calendar day is reported by its number.
  In: `2026-02-30; rent; 100`. Out: `line 1: the day is not a valid day`, exit code 1.
- **AC4.** A line that does not have exactly three fields, or whose purpose is empty, is reported by its number.
  In: line 1 `2026-03-05; food`, line 2 `2026-03-05; ; 4.00`.
  Out: `line 1: expected three fields` and `line 2: the purpose is empty`, exit code 1.
- **AC5.** When any line is wrong, no totals are printed.
  In: the file of AC2 and the month `2026-03`. Out: the output holds no line that starts with `total`, and no per-purpose line.
- **AC6.** An empty file, or a file of only blank lines, gives a plain message and exit code 0.
  In: a file of 0 bytes. Out: `No entries.`, exit code 0.
- **AC7.** A file that does not exist gives a message that names the path, exit code 2, and no file is created.
  In: the path `missing.txt`, which does not exist. Out: `File not found: missing.txt`, exit code 2, and `missing.txt` still does not exist.

## Totals

```yaml
id: SPEC-001.2
version: v1
title: Total per purpose and in all, for one month
traces_to: [REQ-001]
```

Acceptance criteria:

- **AC8.** For a file with no wrong line, the output lists each purpose of the asked month with its total, in the order of the
  purpose text, and then the total of all.
  In: `2026-03-05; food; 12.50`, `2026-03-09; bus; 2.00`, `2026-03-20; food; 7.50`, month `2026-03`.
  Out: `bus 2.00`, `food 20.00`, `total 22.00`, exit code 0.
- **AC9.** Only lines of the asked month are added.
  In: `2026-02-28; food; 5.00`, `2026-03-01; food; 3.00`, month `2026-03`. Out: `food 3.00`, `total 3.00`.
- **AC10.** A month with no lines gives a plain message and exit code 0.
  In: the file of AC9 and the month `2026-04`. Out: `No entries for 2026-04.`, exit code 0.
- **AC11.** Sums are exact in decimals, not in binary floating point.
  In: `2026-03-01; a; 0.10`, `2026-03-02; a; 0.20`, month `2026-03`. Out: `a 0.30`, `total 0.30`.

## The person's file and the command

```yaml
id: SPEC-001.3
version: v1
title: The file stays unchanged; the command and its limits
traces_to: [REQ-001]
```

Acceptance criteria:

- **AC12.** The person's file is byte-for-byte the same after any run: a run with totals, with a wrong line, with a month of no
  lines, and one that fails. The program opens the file for reading only, and creates no other file.
  In: any of those runs on a file whose SHA-256 is noted before. Out: the SHA-256 after is the same, and the folder holds no new file.
- **AC13.** The command is `python spend.py FILE YYYY-MM`. With the wrong number of arguments, or a month that is not `YYYY-MM`
  with a month from 01 to 12, it prints a short usage line and exits with code 2.
  In: `python spend.py data.txt 2026-13`. Out: a line that starts `usage:`, exit code 2.
- **AC14.** The program imports only modules of the Python standard library, and opens no network connection.
  In: the source of the program. Out: every imported top-level module is in `sys.stdlib_module_names`, and none of `socket`,
  `urllib`, `http`, `ftplib`, `smtplib` is imported.
