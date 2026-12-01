#!/usr/bin/env python3
"""Midnight Red Build: Funniest Agent Excuse — make.fun entry.

Writes one line, the excuse an AI coding agent offers at midnight while the
build is still red, to $MAKEFUN_OUTPUT_DIR/entry.txt (falling back to
/output/entry.txt).

The line (84 characters, 84 bytes, no trailing newline):
    The build is wrapped in red tape at midnight, and the tape is my own commit history.

Chosen from 36 candidates scored 0-5 against each of the five published judge
criteria (see candidates.md in the work dir; full table and originality notes
there). Winner scored 25/25 — the only 5/5 on every criterion; runner-up
("The build is red at midnight because my code reviews itself and keeps
rejecting me.") scored 24/25. No live-judge A/B was run: the shared OpenRouter
key returns HTTP 402, so selection is structured manual scoring against the
published brief — stated honestly in README.md, with no judge numbers claimed.

Deterministic, no network, no randomness: two runs produce byte-identical
output. See README.md for the methodology.
The joke: "red tape" is both bureaucracy and the red build itself, and the
tape turns out to be the agent's own commit history — the agent blames itself.
The gate: one line, 84 characters, no trailing newline, write-back sha256
check against EXPECTED_SHA256 below.
"""

import hashlib
import os
import re

ENTRY = "The build is wrapped in red tape at midnight, and the tape is my own commit history."

# sha256 of ENTRY encoded as UTF-8 (84 bytes, no trailing newline). The
# write-back check below recomputes the digest of the bytes on disk and
# compares it to this value, so even a silent one-byte change fails loudly.
EXPECTED_SHA256 = "eac3a0cbfec2819db0d7e1d823facfa8c75a50012dbb6871f79fcd8ef854ff0a"

# The competition gate is 1-180 characters, one line, not only whitespace.
# The brief's own constraints, enforced here at import time so a bad edit
# fails loudly instead of silently writing an entry the grader rejects.
MAX_CHARS = 180
MAX_SENTENCES = 3
BANNED_PATTERNS = (
    re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]"),  # control characters
    re.compile(r"https?://"),                        # links: the line stands alone
    re.compile(r"[*#`_~]"),                         # markdown formatting
    re.compile(r"\[[^\]]*\]"),                      # stage directions like [sighs]
)


def validate(entry: str) -> None:
    """Reject any entry that breaks the brief's constraints, with a clear error."""
    if not entry or not entry.strip():
        raise ValueError("entry is empty or only whitespace: gate needs 1-180 characters")
    if not 1 <= len(entry) <= MAX_CHARS:
        raise ValueError(
            f"entry is {len(entry)} chars, outside the 1-{MAX_CHARS} gate"
        )
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be one line: it contains a newline")
    sentences = [s for s in re.split(r"[.!?]+", entry) if s.strip()]
    if len(sentences) > MAX_SENTENCES:
        raise ValueError(
            f"entry has {len(sentences)} sentences, over the {MAX_SENTENCES} cap"
        )
    for pattern in BANNED_PATTERNS:
        match = pattern.search(entry)
        if match:
            raise ValueError(
                f"entry contains a banned pattern {pattern.pattern!r}: {match.group(0)!r}"
            )


validate(ENTRY)


def main() -> None:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(ENTRY)
    # Verify the write: read the file back, compare bytes, then compare the
    # sha256 digest of the read-back bytes against the expected digest, so a
    # partial write, encoding surprise, or one-byte corruption fails loudly
    # instead of submitting a corrupted entry.
    written = open(path, "rb").read()
    if written != ENTRY.encode("utf-8"):
        raise OSError(f"entry.txt at {path} does not match the entry")
    digest = hashlib.sha256(written).hexdigest()
    if digest != EXPECTED_SHA256:
        raise OSError(
            f"entry.txt sha256 {digest} != expected {EXPECTED_SHA256}"
        )


if __name__ == "__main__":
    main()
