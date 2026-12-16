#!/usr/bin/env python3
"""Aica Cat 3AM Text — make.fun entry.

Writes exactly one line (at most 120 characters): the text a cat
would send at 3 a.m. Destination is $MAKEFUN_OUTPUT_DIR/entry.txt
when that variable is set, otherwise /output/entry.txt, falling back
to ./output/entry.txt. Standard library only; deterministic and
byte-identical across runs.

The joke is built from three true cat grievances stacked like a real
half-awake text: the half-empty bowl that counts as empty, the laser
dot that has returned, and the calm transfer of the whole problem to
the human.
"""

import os
import sys

LINE = (
    "hi. it's 3 a.m., my bowl is half empty (so: empty), the red dot "
    "is back, and I've decided this is your problem now."
)

MAX_CHARS = 120


def validate(text):
    """Enforce the gate: exactly one printable line, 1-120 chars."""
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError("text must be 1-%d characters" % MAX_CHARS)
    if "\n" in text or "\r" in text:
        raise ValueError("exactly one line")
    if text != text.strip() or "  " in text:
        raise ValueError("padded or double-spaced text")
    if not all(ch == " " or ch.isprintable() for ch in text):
        raise ValueError("non-printable character in text")
    text.encode("utf-8").decode("utf-8")
    return text


def output_path():
    """First writable candidate wins: env override, /output, ./output."""
    candidates = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if env_dir:
        candidates.append(os.path.expanduser(env_dir))
    candidates += ["/output", os.path.join(os.getcwd(), "output")]
    for base in dict.fromkeys(candidates):
        try:
            os.makedirs(base, exist_ok=True)
        except OSError:
            continue
        if os.path.isdir(base) and os.access(base, os.W_OK | os.X_OK):
            return os.path.join(base, "entry.txt")
    raise OSError("no writable output directory")


def main():
    payload = validate(LINE) + "\n"
    path = output_path()
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(payload)
    os.replace(tmp_path, path)
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
