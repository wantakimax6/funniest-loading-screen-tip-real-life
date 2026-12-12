"""Funniest Loading Screen Tip for Real Life Wins.

Writes one loading screen tip -- a single sentence of at most 25 words
about surviving everyday adult life -- to ``entry.txt`` in the output
directory.

The output directory is taken from the ``MAKEFUN_OUTPUT_DIR`` environment
variable when set, and defaults to ``/output`` as the bounty rules
require. Nothing is ever written into the repository itself, so the
program works when the repository is mounted read-only and from any
working directory.
"""

from __future__ import annotations

import os
from pathlib import Path

# The tip, built for a first-read laugh in loading screen voice: it opens
# with the fake-helpful "Tip:" label, frames a familiar adult indignity
# (the back that now complains every morning) as game patch notes, and
# turns once, cleanly, on the feature the latest update removed --
# bending over without the involuntary sound effects. One sentence, one
# turn, no list of complaints, and quotable enough to send to a friend
# who also groans at the laundry basket.
TIP = (
    "Tip: Your back releases patch notes every morning; today's update "
    "removed bending over without sound effects."
)

MAX_WORDS = 25
MAX_CHARACTERS = 160


def validate_tip(text: str) -> str:
    """Return ``text`` unchanged if it satisfies the bounty gate and brief.

    The gate requires UTF-8 text of 1 to 160 characters that is not only
    white space. The brief additionally promises a single sentence of at
    most 25 words in loading screen voice, so those properties are
    checked here too; a failure is a programming error and should stop
    the run loudly rather than emit an invalid entry.
    """
    if not isinstance(text, str):
        raise TypeError("tip must be a string")
    if text != text.strip():
        raise ValueError("tip must not have leading or trailing space")
    if not text or not text.strip():
        raise ValueError("tip must not be empty or whitespace-only")
    if any(ch in text for ch in ("\n", "\r", "\t", "\v", "\f", "\0")):
        raise ValueError("tip must be a single line without control characters")
    if not 1 <= len(text) <= MAX_CHARACTERS:
        raise ValueError(
            f"tip is {len(text)} characters, outside the "
            f"1-{MAX_CHARACTERS} character range"
        )
    words = text.split()
    if not 1 <= len(words) <= MAX_WORDS:
        raise ValueError(
            f"tip is {len(words)} words, outside the 1-{MAX_WORDS} word range"
        )
    if "  " in text:
        raise ValueError("tip must not contain double spaces")
    if any(ch != " " and ch.isspace() for ch in text):
        raise ValueError("tip must use plain spaces only")
    # Loading screen voice: the fake-helpful label comes first.
    if not text.startswith("Tip: "):
        raise ValueError("tip must open with the loading screen label")
    # One sentence: exactly one full stop, and it ends the line. The
    # semicolon carries the turn without starting a second sentence.
    if text.count(".") != 1 or not text.endswith("."):
        raise ValueError("tip must be a single sentence ending in a full stop")
    if any(ch in text for ch in ("!", "?")):
        raise ValueError("tip must not add extra sentence-ending punctuation")
    # Second person, as a loading screen addresses the player.
    if " your " not in text.lower():
        raise ValueError("tip must address the reader in second person")
    # The text must survive a UTF-8 round trip exactly, with no
    # replacement characters or lone surrogates sneaking through.
    encoded = text.encode("utf-8", errors="strict")
    if encoded.decode("utf-8", errors="strict") != text:
        raise ValueError("tip is not clean UTF-8 text")
    if "\ufffd" in text:
        raise ValueError("tip must not contain replacement characters")
    # Revision after a clean-room re-read of the brief: a loading screen
    # renders in a plain game font, so the tip must stay inside printable
    # ASCII (apostrophes included), carry no markdown or markup that a
    # renderer could reinterpret, and every word must contain at least
    # one letter so no stray punctuation token can pad the word count.
    if any(not 0x20 <= ord(ch) <= 0x7E for ch in text):
        raise ValueError("tip must be printable ASCII for the game font")
    if any(ch in text for ch in ("*", "_", "`", "<", ">", "[", "]", "{", "}")):
        raise ValueError("tip must not contain markup characters")
    if text.count("'") % 2 == 1 and "n't" not in text and "'s " not in text:
        raise ValueError("tip has an unbalanced apostrophe")
    for word in words:
        if not any(ch.isalpha() for ch in word):
            raise ValueError(f"word {word!r} contains no letter")
    return text


def output_path() -> Path:
    """Resolve where ``entry.txt`` goes, independent of the working dir."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    directory = Path(configured) if configured else Path("/output")
    return directory / "entry.txt"


def main() -> None:
    tip = validate_tip(TIP)
    destination = output_path()
    destination.parent.mkdir(parents=True, exist_ok=True)
    # One line, no trailing newline games: the file holds exactly the
    # validated tip, byte for byte, on every run.
    destination.write_text(tip, encoding="utf-8")
    # Pin the mode explicitly: the grader reads entry.txt as another
    # user, and a restrictive umask must not make the entry unreadable.
    os.chmod(destination, 0o644)
    # Read-back check: what landed on disk must be byte-identical to the
    # validated tip -- exactly one line, no added newline, no truncation.
    written = destination.read_bytes()
    if written != tip.encode("utf-8"):
        raise OSError("written entry does not match the validated tip")
    if written.count(b"\n") != 0 or written.count(b"\r") != 0:
        raise OSError("written entry must contain exactly one line")


if __name__ == "__main__":
    main()
