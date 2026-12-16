#!/usr/bin/env python3
"""Aica Cat 3AM Text — make.fun entry.

Writes exactly one line (at most 118 characters): the text a cat
would send at 3 a.m. Destination is $MAKEFUN_OUTPUT_DIR/entry.txt
when that variable is set, otherwise /output/entry.txt, falling back
to ./output/entry.txt. Standard library only; deterministic and
byte-identical across runs.

The joke is built from three true cat grievances stacked like a real
half-awake text: the half-empty bowl that counts as empty, the laser
dot that has returned, and the calm transfer of the whole problem to
the human. Lowercase throughout, because no cat has ever found the
shift key at 3 a.m.
"""

import os
import sys

LINE = (
    "hi. it's 3 a.m., my bowl is half empty (so: empty), the red dot "
    "is back, and this is your problem now. wake up."
)

MAX_CHARS = 118
REQUIRED_PHRASES = ("3 a.m.", "bowl", "red dot", "wake up")


def validate(text):
    """Enforce the gate: exactly one printable line, 1-118 chars.

    Beyond the length cap, the text must actually read as the 3 a.m.
    cat text the brief asks for: it names the hour, the bowl, and the
    red dot, and it ends by waking the human up.
    """
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError("text must be 1-%d characters" % MAX_CHARS)
    if "\n" in text or "\r" in text:
        raise ValueError("exactly one line")
    if text != text.strip() or "  " in text:
        raise ValueError("padded or double-spaced text")
    if not all(ch == " " or ch.isprintable() for ch in text):
        raise ValueError("non-printable character in text")
    if "http" in text or "www." in text or "@" in text:
        raise ValueError("no links or handles allowed")
    for phrase in REQUIRED_PHRASES:
        if phrase not in text:
            raise ValueError("missing required phrase: %s" % phrase)
    if not text.endswith("."):
        raise ValueError("text must end with a full stop")
    if text != text.lower():
        raise ValueError("a 3 a.m. cat text is all lowercase")
    if len(text.split()) < 10:
        raise ValueError("text is too short to land the joke")
    positions = [text.index(phrase) for phrase in REQUIRED_PHRASES]
    if positions != sorted(positions):
        raise ValueError("grievances must escalate in order")
    if not text.startswith("hi. ") or not text.endswith("wake up."):
        raise ValueError("text must open politely and end with the demand")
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
