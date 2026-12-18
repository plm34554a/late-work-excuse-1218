#!/usr/bin/env python3
"""Write one funny excuse for being late to work.

The competition asks for a single line, at most 160 characters,
written by a program to /output/entry.txt.  The sealed gate accepts
UTF-8 text of 1 to 500 characters that is not only whitespace, but
this program enforces the stricter brief from the task itself:
exactly one line, no longer than 160 characters.

The excuse was chosen for three qualities a pairwise judge can
actually reward: it is specific (one hidden shoe, one search party),
it is sayable out loud to a real boss without swearing or blaming
traffic for the thousandth time, and it lands its joke at the very
end, where a one-liner should.  A toddler who hides a shoe and then
helpfully joins the search is a tiny criminal returning to the
scene, and everybody who has met a toddler knows it.
"""

import os
import stat
import sys

# The entry: one sentence, one image, one punchline at the end.
EXCUSE = (
    "Sorry I'm late — my toddler hid my shoe, then joined the "
    "search party with the confidence of a tiny criminal "
    "returning to the scene."
)

# Limits from the brief and from the gate, kept separate so a future
# edit cannot quietly drift past either one.
MAX_BRIEF_CHARS = 160
MAX_GATE_CHARS = 500
DEFAULT_OUTPUT = "/output/entry.txt"


def validate(text):
    """Raise ValueError unless *text* satisfies the whole contract."""
    if not isinstance(text, str):
        raise ValueError("excuse must be text")
    if not text.strip():
        raise ValueError("excuse must not be only whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("excuse must be exactly one line")
    if text != text.strip():
        raise ValueError("excuse must not have leading/trailing space")
    if len(text) > MAX_BRIEF_CHARS:
        raise ValueError(
            "excuse is %d characters; brief allows %d"
            % (len(text), MAX_BRIEF_CHARS)
        )
    if len(text) > MAX_GATE_CHARS:
        raise ValueError("excuse exceeds the gate limit")
    # It has to read as an excuse for lateness, not a random joke.
    lowered = text.lower()
    if "late" not in lowered:
        raise ValueError("excuse never mentions being late")
    # One sentence: a single terminal full stop, at the end.
    if not text.endswith(".") or text.count(".") != 1:
        raise ValueError("excuse must be one sentence ending in '.'")
    # Sayable in one breath at a doorway: no double spaces, no tabs,
    # and a word count a person could actually deliver standing up.
    if "  " in text or "\t" in text:
        raise ValueError("excuse must use single spaces only")
    words = text.split(" ")
    if not 8 <= len(words) <= 32:
        raise ValueError("excuse should be 8 to 32 words, got %d"
                         % len(words))
    # Encodable as UTF-8, which the gate requires.
    text.encode("utf-8")
    return text


def output_path(argv):
    """Where to write: argv[1] if given, else the kit's path."""
    if len(argv) > 1 and argv[1]:
        return argv[1]
    return os.environ.get("ENTRY_OUTPUT", DEFAULT_OUTPUT)


def write_entry(path, text):
    """Write *text* plus a trailing newline, mode 0644."""
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    payload = (text + "\n").encode("utf-8")
    # Write atomically via a sibling temp file so a crash mid-write
    # can never leave a truncated entry for the scorer to read.
    tmp_path = path + ".tmp"
    with open(tmp_path, "wb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())
    os.chmod(tmp_path, stat.S_IRUSR | stat.S_IWUSR
             | stat.S_IRGRP | stat.S_IROTH)
    os.replace(tmp_path, path)
    os.chmod(path, 0o644)
    return len(payload)


def main(argv=None):
    argv = list(sys.argv if argv is None else argv)
    excuse = validate(EXCUSE)
    path = output_path(argv)
    written = write_entry(path, excuse)
    print("wrote %d bytes (%d characters) to %s"
          % (written, len(excuse), path))
    print(excuse)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
