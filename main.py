#!/usr/bin/env python3
"""The Microwave's Best Excuse — make.fun entry.

Writes one excuse line, a single line of at most 280 characters, to
entry.txt under MAKEFUN_OUTPUT_DIR (default /output). Deterministic
by design: stdlib only, no network, no randomness, no clock reads.
Repeated runs produce byte-identical output.

The line: the microwave's defence is not that it failed — it heated
every inch of the burrito except the middle, and the middle is the
one part that seceded. A cold middle is not a broken machine; it is
a middle that filed for independence years ago and now refuses all
outside warmth on principle. Deadpan, first person, one sentence.
"""

import argparse
import hashlib
import os
import sys

LINE = (
    "I heated every inch of your burrito except the middle, which "
    "filed for independence years ago and refuses all outside warmth "
    "on principle."
)

MAX_LINE_CHARS = 280  # competition ceiling for the single line


def build_line():
    """Return the one-line excuse to enter.

    The result must be exactly one line of 1 to 280 characters, with
    no trailing newline and no embedded newline.
    """
    text = LINE
    if not isinstance(text, str):
        raise TypeError("line must be a string")
    if not 1 <= len(text) <= MAX_LINE_CHARS:
        raise ValueError(
            "line must be 1-%d characters, got %d"
            % (MAX_LINE_CHARS, len(text))
        )
    if text.endswith("\n") or text.endswith("\r"):
        raise ValueError("line must not end with a newline")
    if "\n" in text or "\r" in text:
        raise ValueError("line must be a single line: no embedded newline")
    if not text.strip():
        raise ValueError("line must not be blank")
    if text != text.strip():
        raise ValueError("line must not have leading or trailing whitespace")
    # Invisible characters would pass the gate while hiding in the
    # judged text (a zero-width space is not a visible character, so
    # the line would look shorter than it is). Reject them, and any
    # control character, outright.
    invisible = (
        "\u200b"  # zero-width space
        "\u200c"  # zero-width non-joiner
        "\u200d"  # zero-width joiner
        "\ufeff"  # byte order mark
        "\u00ad"  # soft hyphen
        "\u2060"  # word joiner
    )
    if any(ch in text for ch in invisible):
        raise ValueError("line must not contain invisible characters")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        raise ValueError("line must not contain control characters")
    return text


def write_entry(out_dir):
    """Validate the line and write it to entry.txt under out_dir."""
    line = build_line()
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    data = line.encode("utf-8")
    with open(out_path, "wb") as f:
        f.write(data)
    # Read-back check: what landed on disk must be exactly the line,
    # and its character count must still sit inside the gate.
    with open(out_path, "rb") as f:
        on_disk = f.read()
    if on_disk != data:
        raise RuntimeError("read-back check failed: entry.txt differs")
    if not 1 <= len(on_disk.decode("utf-8")) <= MAX_LINE_CHARS:
        raise RuntimeError("read-back check failed: char count outside gate")
    digest = hashlib.sha256(on_disk).hexdigest()
    print("wrote %s (%d chars, %d bytes, sha256 %s)"
          % (out_path, len(line), len(data), digest))
    return out_path


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Write the one-line microwave excuse to entry.txt.")
    parser.add_argument(
        "--out-dir", default=None,
        help="output directory (default: $MAKEFUN_OUTPUT_DIR or /output)")
    parser.add_argument(
        "--verify-only", action="store_true",
        help="only validate the line, do not write entry.txt")
    args = parser.parse_args(argv)
    if args.verify_only:
        line = build_line()
        print("line valid (%d chars, sha256 %s)"
              % (len(line), hashlib.sha256(line.encode("utf-8")).hexdigest()))
        return 0
    out_dir = args.out_dir or os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    write_entry(out_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
