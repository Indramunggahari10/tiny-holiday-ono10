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
    with open(path, encoding="utf-8") as f:
        back = f.read()
    assert back == ENTRY, "read-back differs from the intended entry"
    assert MIN_CHARS <= len(back) <= MAX_CHARS, len(back)
    assert back.strip(), "entry must not be blank"
    # Structure: a holiday name, a colon, then the celebration line.
    name, sep, celebration = back.partition(": ")
    assert sep and name.endswith("Day"), name
    assert celebration and "\n" not in back, "must be one line"
    return back


def main() -> None:
    path = output_path()
    write_entry(path)
    verify_readback(path)


if __name__ == "__main__":
    main()
