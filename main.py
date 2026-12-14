"""Tiny Holiday entry generator.

Writes one invented holiday (name plus a one-line way to celebrate it,
128 characters, inside the 1-140 gate) to ``entry.txt`` inside
``OUTPUT_DIR`` (default ``/output``), then reads it back and asserts the
bytes on disk are exactly the intended entry. The text is a fixed
literal, so every run is byte-identical: no timestamps, randomness, or
environment input leak into the holiday.
"""

import os

ENTRY = (
    "Pocket Sun Day: carry an orange in your pocket all day; at sunset, "
    "peel it slowly and give the first slice to whoever's nearest."
)

MIN_CHARS = 1
MAX_CHARS = 140
EXPECTED_CHARS = 128
EXPECTED_NAME = "Pocket Sun Day"
EXPECTED_CELEBRATION_START = "carry an orange"


def output_path() -> str:
    """Return where entry.txt should be written, creating the directory."""
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    return os.path.join(out_dir, "entry.txt")


def write_entry(path: str) -> None:
    """Write the fixed holiday to disk as UTF-8, no trailing newline."""
    with open(path, "w", encoding="utf-8") as f:
        f.write(ENTRY)


def verify_readback(path: str) -> str:
    """Read the file back and assert it is exactly the intended entry."""
    with open(path, "rb") as f:
        raw = f.read()
    # Byte-level checks: UTF-8 round-trip, no trailing newline, no BOM.
    back = raw.decode("utf-8")
    assert back.encode("utf-8") == raw, "entry must round-trip as UTF-8"
    assert not raw.endswith(b"\n"), "entry must not end with a newline"
    assert not raw.startswith(b"\xef\xbb\xbf"), "entry must not carry a BOM"
    assert back == ENTRY, "read-back differs from the intended entry"
    assert MIN_CHARS <= len(back) <= MAX_CHARS, len(back)
    assert len(back) == EXPECTED_CHARS, (
        f"entry must be exactly {EXPECTED_CHARS} chars, got {len(back)}"
    )
    assert back.strip(), "entry must not be blank"
    assert back == back.strip(), "entry must not have surrounding whitespace"
    # Structure: a holiday name, a colon, then the celebration line.
    name, sep, celebration = back.partition(": ")
    assert sep and name.endswith("Day"), name
    assert name == EXPECTED_NAME, f"holiday name must be {EXPECTED_NAME!r}, got {name!r}"
    assert celebration.startswith(EXPECTED_CELEBRATION_START), (
        f"celebration must start with {EXPECTED_CELEBRATION_START!r}"
    )
    assert celebration and "\n" not in back, "must be one line"
    assert "\r" not in back and "\t" not in back, "must be plain one-line text"
    # Sunset/share arc: pocketed orange by day, shared at sunset.
    for phrase in (
        "orange in your pocket",
        "all day",
        "at sunset",
        "peel it slowly",
        "first slice",
        "whoever's nearest",
    ):
        assert phrase in celebration, f"missing phrase: {phrase!r}"
    # The day-long carry comes before the sunset sharing.
    assert celebration.index("orange in your pocket") < celebration.index(
        "at sunset"
    ), "carry must precede sunset"
    assert celebration.index("at sunset") < celebration.index(
        "first slice"
    ), "sunset must precede the shared slice"
    assert back.endswith("."), "entry must end with a full stop"
    return back


def main() -> None:
    path = output_path()
    write_entry(path)
    verify_readback(path)


if __name__ == "__main__":
    main()
