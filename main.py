#!/usr/bin/env python3
"""What Your Phone Battery Really Thinks of You — one line, at 3%."""

import os
import tempfile

LINE = "I'm at 3% because you filmed your lunch from four angles and still ate it cold."

MAX_WORDS = 25
MAX_CHARS = 200


def validate(line):
    """Enforce the competition limits before anything is written."""
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    words = line.split()
    if not words:
        raise ValueError("entry must not be empty")
    if len(words) > MAX_WORDS:
        raise ValueError(f"entry is {len(words)} words; limit is {MAX_WORDS}")
    if len(line) > MAX_CHARS:
        raise ValueError(f"entry is {len(line)} chars; limit is {MAX_CHARS}")
    return line


def atomic_write(path, text):
    """Write via a temp file in the same directory, then rename into place."""
    directory = os.path.dirname(path) or "."
    os.makedirs(directory, exist_ok=True)
    try:
        # A directory this program creates must be enterable by the grader's
        # reader; a pre-existing /output is the grader's to mode, so a
        # refused chmod there is not an error.
        os.chmod(directory, 0o755)
    except OSError:
        pass
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        # mkstemp creates the file mode 0600; the grader reads the output as
        # a different user, so make it world-readable before the rename.
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    return path


def candidate_paths():
    """Preferred grader path first, local fallback second."""
    return ("/output/entry.txt", os.path.join("output", "entry.txt"))


def write_line(line):
    last_error = None
    for path in candidate_paths():
        try:
            return atomic_write(path, line + "\n")
        except OSError as exc:
            last_error = exc
    raise last_error


def main():
    line = validate(LINE)
    write_line(line)
    print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
