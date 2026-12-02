#!/usr/bin/env python3
"""The Microwave's Best Excuse — make.fun entry.

The program writes a single excuse line to entry.txt inside the
output directory named by MAKEFUN_OUTPUT_DIR (or /output when that
is unset). It is deterministic on purpose: only the standard
library, no network, no random choices, no reading the clock, so
every run writes the same bytes.

The excuse itself is the microwave speaking for its own defence.
It did heat the burrito — every inch of it except the middle, and
the middle is not its fault: the middle filed for independence
years ago and now refuses all outside warmth on principle. One
sentence, first person, deadpan.
"""

import hashlib
import os
import sys
from pathlib import Path

EXCUSE = (
    "I heated every inch of your burrito except the middle, which "
    "filed for independence years ago and refuses all outside warmth "
    "on principle."
)

CHAR_LIMIT = 280  # the competition's ceiling, counted in characters

# Characters that look like nothing but are not nothing: a zero-width
# space or a soft hyphen would let the judged text hide length the
# eye cannot see, so the excuse must not contain any of them.
INVISIBLE = "\u200b\u200c\u200d\ufeff\u00ad\u2060"


def excuse():
    """Return the excuse line, rejecting anything that breaks the gate.

    The gate is the competition's own: one line, 1 to 280 characters,
    no trailing newline, no hidden or control characters.
    """
    text = EXCUSE
    if type(text) is not str:
        raise TypeError("the excuse has to be text")
    size = len(text)
    if size < 1 or size > CHAR_LIMIT:
        raise ValueError(
            "the excuse has to be 1-%d characters, not %d"
            % (CHAR_LIMIT, size)
        )
    if text[-1] in "\r\n":
        raise ValueError("the excuse must not end on a newline")
    if "\n" in text or "\r" in text:
        raise ValueError("the excuse has to be one line, not several")
    stripped = text.strip()
    if not stripped:
        raise ValueError("the excuse must not be blank")
    if stripped != text:
        raise ValueError("the excuse must not be padded with spaces")
    if any(ch in INVISIBLE for ch in text):
        raise ValueError("the excuse must not hide invisible characters")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in text):
        raise ValueError("the excuse must not hold control characters")
    return text


def write_excuse(out_dir):
    """Check the excuse, write it, and prove the disk copy matches."""
    text = excuse()
    folder = Path(out_dir)
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "entry.txt"
    payload = text.encode("utf-8")
    target.write_bytes(payload)
    back = target.read_bytes()
    if back != payload:
        raise RuntimeError("entry.txt on disk is not the excuse")
    decoded = back.decode("utf-8")
    if decoded != text:
        raise RuntimeError("entry.txt on disk reads back differently")
    if len(decoded) > CHAR_LIMIT:
        raise RuntimeError("entry.txt on disk breaks the character gate")
    digest = hashlib.sha256(back).hexdigest()
    print(
        "wrote %s: %d characters, %d bytes, sha256 %s"
        % (target, len(text), len(payload), digest)
    )
    return target


def parse_args(argv):
    """Read --out-dir and --verify-only off the command line.

    Returns (out_dir, verify_only). Anything else is a usage error
    that exits 1; --help prints the usage and exits 0.
    """
    out_dir = None
    verify_only = False
    rest = list(argv)
    while rest:
        arg = rest.pop(0)
        if arg == "--verify-only":
            verify_only = True
        elif arg == "--out-dir":
            if not rest:
                print("usage: main.py [--out-dir DIR] [--verify-only]",
                      file=sys.stderr)
                raise SystemExit(1)
            out_dir = rest.pop(0)
        elif arg in ("-h", "--help"):
            print("usage: main.py [--out-dir DIR] [--verify-only]")
            raise SystemExit(0)
        else:
            print("usage: main.py [--out-dir DIR] [--verify-only]",
                  file=sys.stderr)
            raise SystemExit(1)
    return out_dir, verify_only


def main(argv=None):
    out_dir, verify_only = parse_args(
        sys.argv[1:] if argv is None else argv)
    if verify_only:
        text = excuse()
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        print("excuse is valid: %d characters, sha256 %s"
              % (len(text), digest))
        return 0
    folder = out_dir or os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    write_excuse(folder)
    return 0


if __name__ == "__main__":
    sys.exit(main())
