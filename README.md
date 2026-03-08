# Forensic Sanitizer

Windows forensic artifact cleanup utility.

## Features

- Clear Windows Event Logs (Application, Security, System)
- Clear Prefetch files
- Restore file timestamps
- Clear recent items

## Usage

```python
python "process injector.py"
```

## Functions

- `clear_event_logs(dry_run=True)` - Clears specified event logs
- `clear_prefetch(dry_run=True)` - Removes prefetch files
- `restore_timestamps(path, times, dry_run=True)` - Restores file timestamps
- `clear_recent(dry_run=True)` - Clears recent items

Set `dry_run=False` to actually perform the operations.

