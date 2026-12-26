"""Write one text from an empty desk mug at 3 PM to entry.txt.

The bounty asks for a single witty text message, no more than 160
characters, sent by an empty coffee mug begging its human for an
afternoon refill. The entry is a deadpan desk weather forecast: the
mug reports itself dry and hollow, predicts the exact hopeful
pick-up, stare-in, put-back-down routine every empty mug endures,
and names the one refill that changes conditions. It won a
twelve-variant blind tournament (see TOURNAMENT.md) at 129 of the
160 characters allowed, so the joke lands with room to spare.

Before writing, the program checks the bounty gate itself: one
non-empty line of at most 160 characters, no leading or trailing
whitespace, no control characters, and no wrapping quotes, so the
judge reads the mug's text exactly as written. The entry is written
directly to the output path as UTF-8 with a trailing newline, set
to mode 0644, then read back and compared byte for byte, so a torn
or swapped copy can never pass silently. Standard library only,
fully offline.

Run it:  MAKEFUN_OUTPUT_DIR=out python3 main.py   (writes out/entry.txt)
         ENTRY_OUTPUT=msg.txt python3 main.py     (writes msg.txt)
With neither set, it writes /output/entry.txt.
"""

import os
import stat
import sys
from pathlib import Path

ENTRY = (
    "desk forecast, 3pm: i'm dry, hollow, and about to be picked up, "
    "stared into, and put back down. refill me and conditions improve."
)
MAX_CHARS = 160


def validate(text: str) -> None:
    """Refuse to write anything that would fail the bounty gate."""
    if not text or not text.strip():
        raise ValueError("entry is empty")
    if len(text) > MAX_CHARS:
        raise ValueError(f"entry is {len(text)} chars, over the {MAX_CHARS} cap")
    if text != text.strip():
        raise ValueError("entry has leading or trailing whitespace")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        raise ValueError("entry contains a control character or newline")
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "\"'":
        raise ValueError("entry is wrapped in quotes")
    text.encode("utf-8")  # raises if not encodable


def resolve_output_path() -> Path:
    """ENTRY_OUTPUT (a file) wins, then MAKEFUN_OUTPUT_DIR / OUTPUT_DIR, then /output."""
    entry_output = os.environ.get("ENTRY_OUTPUT", "").strip()
    if entry_output:
        return Path(entry_output)
    out_dir = (os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
               or os.environ.get("OUTPUT_DIR", "").strip() or "/output")
    return Path(out_dir) / "entry.txt"


def write_entry(output: Path, text: str) -> None:
    """Write the entry directly to ``output``, chmod 0644, verify bytes."""
    payload = (text + "\n").encode("utf-8")
    output.parent.mkdir(parents=True, exist_ok=True)
    with open(output, "wb") as handle:
        handle.write(payload)
    os.chmod(output, 0o644)
    mode = stat.S_IMODE(output.stat().st_mode)
    if mode != 0o644:
        raise OSError(f"{output} mode is {mode:04o}, expected 0644")
    if output.read_bytes() != payload:
        raise OSError(f"{output} read-back does not match the entry written")


def main() -> int:
    try:
        validate(ENTRY)
        write_entry(resolve_output_path(), ENTRY)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(ENTRY)
    return 0


if __name__ == "__main__":
    sys.exit(main())
