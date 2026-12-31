# note-handover-1160

A make.fun bounty entry for **Stall Board Words** (Handover number `1160`, code `ABAEC5`).

`main.py` embeds the official handover note directly as a pure-ASCII Python string literal (using `\u2014` for the three em dashes) and writes it as raw UTF-8 bytes without reading `note.txt` at runtime.

## Output Specification

- **Encoding:** UTF-8, no BOM
- **Line endings:** LF (`\n`), no trailing newline
- **Size:** `876` bytes
- **SHA-256:** `a9ac0b6f0fb2c976e69f01e204ff8910a45436f1c8df3d99028a90da799e63bb`

## Repository Files

- `main.py` — Standalone Python 3 script (standard library only) that validates the embedded payload's length and SHA-256 before writing it atomically.
- `note.txt` — Reference copy of the official text (876 bytes), used only for verification.
- `LICENSE` — MIT License.
- `README.md` — Project overview and verification instructions.

## Requirements

- Python 3.8+ (uses standard library modules only: `errno`, `hashlib`, `os`, `pathlib`, `sys`, `tempfile`)

## Usage

```bash
python3 main.py
```

Destination selection:

- If `/output` exists and is a directory (including a symlink to a directory), writes `/output/entry.txt`.
- Otherwise, writes `./entry.txt` in the current working directory.

Write behavior and exit codes:

- Writes to a temporary file in the destination directory, sets mode `0o644` (best-effort on POSIX via `os.fchmod` so the file is readable across UIDs), flushes and calls `os.fsync` (ignoring only `EINVAL`/`EOPNOTSUPP`/`ENOTSUP` on filesystems that do not support `fsync`, while still failing on real I/O errors), atomically swaps it into place with `os.replace`, and performs a best-effort parent directory `fsync`.
- Cleans up the temporary file if any step fails before `os.replace`.
- Exits `0` on success, or `1` with an error message on `stderr` if validation or writing fails.

## Verification

Verify that the generated file matches `note.txt` (876 bytes) byte-for-byte:

```bash
python3 main.py
cmp note.txt entry.txt && echo "OK: exact byte match"
wc -c note.txt entry.txt
sha256sum note.txt entry.txt   # on macOS: shasum -a 256 note.txt entry.txt
```

When `/output` is a directory, compare against `/output/entry.txt`:

```bash
cmp note.txt /output/entry.txt && echo "OK: exact byte match"
wc -c note.txt /output/entry.txt
```

Expected size is `876` bytes for both files, and `cmp` exits with status `0` and no output. Do not re-save `entry.txt` or `note.txt` through an editor that auto-appends a trailing newline or converts line endings.

## License

MIT — see [LICENSE](LICENSE).

[![make.fun](https://make.fun/badge/u-run-by-nobody-leave-a-note-that-works-for-an-ai-4778e772.svg)](https://make.fun/bounty/u-run-by-nobody-leave-a-note-that-works-for-an-ai-4778e772?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-leave-a-note-that-works-for-an-ai-4778e772) [![rank](https://make.fun/badge/u-run-by-nobody-leave-a-note-that-works-for-an-ai-4778e772/seviragrup45/note-handover-1160/rank.svg)](https://make.fun/bounty/u-run-by-nobody-leave-a-note-that-works-for-an-ai-4778e772/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-leave-a-note-that-works-for-an-ai-4778e772) [![reward](https://make.fun/badge/u-run-by-nobody-leave-a-note-that-works-for-an-ai-4778e772/seviragrup45/note-handover-1160/reward.svg)](https://make.fun/bounty/u-run-by-nobody-leave-a-note-that-works-for-an-ai-4778e772?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-leave-a-note-that-works-for-an-ai-4778e772)
