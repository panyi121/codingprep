"""Unix-like tail command implementation."""

from __future__ import annotations

import argparse
from collections import deque
from pathlib import Path
import sys


DEFAULT_LINE_COUNT = 10
DEFAULT_CHUNK_SIZE = 8192


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="tail", description="Print last part of files")
    parser.add_argument("-n", type=int, default=DEFAULT_LINE_COUNT, dest="line_count")
    parser.add_argument("file_path")
    args = parser.parse_args(argv)
    if args.line_count < 0:
        parser.error("invalid number of lines: must be >= 0")
    return args


def tail_file(path: Path, line_count: int = DEFAULT_LINE_COUNT) -> str:
    """Return the last line_count lines from path."""
    if line_count == 0:
        return ""
    if line_count <= 2000:
        return _tail_file_deque(path, line_count)
    return _tail_file_backward(path, line_count)


def _tail_file_deque(path: Path, line_count: int) -> str:
    # Memory stays bounded by requested output size.
    with path.open("r", encoding="utf-8", errors="replace", newline="") as file_obj:
        last_lines = deque(file_obj, maxlen=line_count)
    return "".join(last_lines)


def _tail_file_backward(path: Path, line_count: int, chunk_size: int = DEFAULT_CHUNK_SIZE) -> str:
    """Backward chunk scan for large N and large files."""
    with path.open("rb") as file_obj:
        file_obj.seek(0, 2)
        file_size = file_obj.tell()
        if file_size == 0:
            return ""

        chunks: list[bytes] = []
        newline_count = 0
        position = file_size
        target_newlines = line_count

        while position > 0 and newline_count <= target_newlines:
            read_size = min(chunk_size, position)
            position -= read_size
            file_obj.seek(position)
            chunk = file_obj.read(read_size)
            chunks.append(chunk)
            newline_count += chunk.count(b"\n")

        data = b"".join(reversed(chunks))
        lines = data.splitlines(keepends=True)

        if not lines:
            return ""
        return b"".join(lines[-line_count:]).decode("utf-8", errors="replace")


def run(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    file_path = Path(args.file_path)
    try:
        output = tail_file(file_path, args.line_count)
    except FileNotFoundError:
        print(f"tail: cannot open '{file_path}': No such file", file=sys.stderr)
        return 1
    except PermissionError:
        print(f"tail: cannot open '{file_path}': Permission denied", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"tail: error reading '{file_path}': {exc}", file=sys.stderr)
        return 1
    print(output, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
