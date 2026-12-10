#!/usr/bin/env python3
"""Session Expired, One Line That Hurts — make.fun entry.

Writes one line to /output/entry.txt: the 'your session has expired,
please log in again' notice, rewritten to be as funny and as painful
as possible.

The line targets the sharpest version of the pain: not the login screen
itself, but the three minutes it stole. The session died at 11:58 PM,
the assignment was due at midnight, and by the time you are reading
this it is already 12:01 — late. One visible object (the clock), one
action (the session expiring at 11:58), one payoff (it's 12:01), and
the punchline lands on the final words, with nothing after it to
explain the joke.

Standard library only. Deterministic. No network, no secrets, no input.
Gate: 1-199 characters, one line, valid UTF-8.
"""

import os
import sys

# The entry: one line, 97 characters.
LINE = (
    "Your session expired at 11:58 PM. Your assignment was due at "
    "midnight. Log in again \u2014 it\u2019s 12:01."
)

MAX_CHARS = 199


def candidate_paths():
    """Output locations, in preference order."""
    paths = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        paths.append(os.path.join(env_dir, "entry.txt"))
    paths.append("/output/entry.txt")
    paths.append(os.path.join(os.getcwd(), "out", "entry.txt"))
    return paths


def check_entry():
    """Re-read the written output and verify it against the gate.

    Finds the first existing output file in preference order, reads it
    back, and checks it is exactly LINE, a single line of 1-199
    characters, valid UTF-8. Exit 0 on success, non-zero with a stderr
    message on any failure. Writes nothing.
    """
    for path in candidate_paths():
        if not os.path.exists(path):
            continue
        try:
            with open(path, "rb") as f:
                raw = f.read()
            text = raw.decode("utf-8").rstrip("\n")
        except (OSError, UnicodeDecodeError) as exc:
            print(f"cannot read {path}: {exc}", file=sys.stderr)
            return 1
        if text != LINE.strip():
            print(
                f"output at {path} does not match the entry line",
                file=sys.stderr,
            )
            return 1
        if not (1 <= len(text) <= MAX_CHARS):
            print(
                f"output is {len(text)} chars, must be 1-{MAX_CHARS}",
                file=sys.stderr,
            )
            return 1
        if "\n" in text or "\r" in text:
            print("output must be a single line", file=sys.stderr)
            return 1
        print(
            f"check ok: {path} holds the exact line, "
            f"{len(text)} chars, single line, valid UTF-8 "
            f"(1-{MAX_CHARS} chars)"
        )
        return 0
    print("no output file found to check; run main.py first", file=sys.stderr)
    return 1


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if argv == ["--check"]:
        return check_entry()
    line = LINE.strip()
    if not (1 <= len(line) <= MAX_CHARS):
        print(
            f"entry line is {len(line)} chars, must be 1-{MAX_CHARS}",
            file=sys.stderr,
        )
        return 1
    if "\n" in line or "\r" in line:
        print("entry line must be a single line", file=sys.stderr)
        return 1

    data = (line + "\n").encode("utf-8")
    last_error = None
    for path in candidate_paths():
        try:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            with open(path, "wb") as f:
                f.write(data)
            # Read back what was written: a silent partial write must not
            # pass as a valid entry.
            with open(path, "rb") as f:
                written = f.read().decode("utf-8").rstrip("\n")
            if written != line:
                print(f"read-back mismatch at {path}", file=sys.stderr)
                return 1
            print(f"wrote {len(line)} chars to {path} (read-back verified)")
            return 0
        except (OSError, UnicodeDecodeError) as exc:
            last_error = exc
    print(f"could not write entry.txt: {last_error}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
