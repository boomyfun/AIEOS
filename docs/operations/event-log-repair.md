# Repairing a torn last line of the event log

> - **Status:** a written procedure (proposed), ruled by decisions D-11452 (6) and D-11453 (5) and written under D-11644 (DEF-0030). No command does this: the core has no repair of a damaged last line.

## When it applies

The event log `.aieos/events.jsonl` ends inside its last line, for example after a write that was cut off. A start is then refused with the reason "recover", and its findings hold the line "recover: result 'refused', reason 'log'"; no event can be appended. `records.check_log` then finds that the log does not end with a line feed and, unless only that line feed is missing, that the last line is not one JSON object.

It applies only to that case. If anything before the last line end fails the check, or the watermark of the local store does not cover what would remain, stop: this procedure does not apply.

## Before you start

- Each use is its own decision, made by whoever decides acts on the project (for gov-AIEOS, the decision agent).
- No session runs and no lease is held. No `aieos` command that writes runs until the repair is done.
- Choose a new file outside the repository for the copy of the log. The copy is kept.

## The repair

Save this program outside the repository as `repair_log.py`:

```python
import hashlib
import sys
from pathlib import Path

from aieos_bootstrap import records, writer

root, copy = sys.argv[1], Path(sys.argv[2])
torn = writer.read_log(root)
prefix = torn[:torn.rfind(b'\n') + 1]
if not prefix or prefix == torn:
    sys.exit('stop: the log ends with a line feed, or holds none')
if records.check_log(prefix).findings():
    sys.exit('stop: a fault before the last line')
mark = writer.read_watermark(root)
if mark is not None and not writer.watermark_covers(mark, prefix):
    sys.exit('stop: what would remain does not begin with the bytes the watermark covers')
with open(copy, 'xb') as handle:
    handle.write(torn)
if copy.read_bytes() != torn:
    sys.exit('stop: the copy differs from the log')
with open(writer.log_path(root), 'r+b') as handle:
    handle.truncate(len(prefix))
if writer.read_log(root) != prefix:
    sys.exit('stop: the log does not read back as the kept bytes')
for name, data in (('copy', torn), ('log', prefix), ('removed', torn[len(prefix):])):
    print(name, len(data), hashlib.sha256(data).hexdigest())
```

Run it from the repository's root, with the package on the path:

```
PYTHONPATH=src python repair_log.py <root> <new file for the copy>
```

In PowerShell:

```
$env:PYTHONPATH = 'src'; python repair_log.py <root> <new file for the copy>
```

## Afterwards

- Record the three lines it prints (size and SHA-256 of the copy, of the repaired log and of the removed bytes) with the decision that allowed the repair.
- The repaired log begins with the bytes the watermark covers. The event of the torn line is not in it: find out what act it recorded before that act is repeated.
- Keep the copy.

## Limits

- The program takes no lock; the rule that nothing else writes is the user's to keep.
- It judges the log with the record checker only; it does not compare the log with Git. The next start does that.
