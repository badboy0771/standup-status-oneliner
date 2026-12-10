"""Standup Status: The AI Agent One-Liner.

A tiny program with one job: write a single standup status update, in the
voice of the AI agent giving it, to /output/entry.txt. The line reports all
three beats of a standup -- what shipped, what is being worked on, what is
blocking -- and stays inside the 160-character gate so the sealed scorer
marks it valid.

The line itself is deliberately specific instead of generic: a concrete
number of retries (214), a concrete negotiation partner (the cache), and a
blocker that is the standup itself. No turn-it-off-and-on-again joke, no
hashtags, no throat-clearing -- just the agent reporting its morning.
"""

import os
import sys

# The standup line: shipped / working on / blocked, in one breath.
# 158 characters, one line, no trailing newline in the file.
ENTRY = (
    "Shipped 214 retries without waking a single human, "
    "now negotiating with the cache like a hostage situation; "
    "blocked by a standup that could've been this line."
)

MAX_CHARS = 160
OUTPUT_PATH = "/output/entry.txt"


def build_entry() -> str:
    """Return the status line, enforcing the bounty gate locally."""
    line = " ".join(ENTRY.split())
    if not line:
        raise ValueError("entry is empty")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(f"entry is {len(line)} chars, over the {MAX_CHARS} cap")
    return line


def write_entry(path: str = OUTPUT_PATH) -> str:
    """Write the line to path and make it world-readable (mode 0644).

    The grader runs as an unprivileged user in a read-only cwd, so the
    output file must be created directly at its destination with explicit
    permissions -- never via a 0600 tempfile that the grader cannot read.
    """
    line = build_entry()
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(line)
    os.chmod(path, 0o644)
    return line


def verify_entry(path: str = OUTPUT_PATH) -> str:
    """Re-read the written file and prove it is exactly the entry.

    Guards against a partial write or an encoding surprise: the bytes on
    disk must decode as UTF-8, hold the same single line, and stay within
    the gate. Returns the verified line so main() can report it.
    """
    with open(path, "rb") as handle:
        raw = handle.read()
    text = raw.decode("utf-8")
    if text != build_entry():
        raise ValueError("written file does not match the entry")
    if len(text) > MAX_CHARS:
        raise ValueError("written file exceeds the character cap")
    return text


def main(argv=None) -> int:
    line = write_entry()
    verified = verify_entry()
    assert verified == line, "verification mismatch"
    print(line)
    print(f"({len(line)} characters, verified on disk)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
