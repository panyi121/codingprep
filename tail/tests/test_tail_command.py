from __future__ import annotations

from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import tail_command


def write_text(file_path: Path, text: str) -> None:
    file_path.write_text(text, encoding="utf-8")


def test_default_last_ten_lines(tmp_path: Path) -> None:
    file_path = tmp_path / "sample.txt"
    lines = [f"line-{i}\n" for i in range(1, 21)]
    write_text(file_path, "".join(lines))

    output = tail_command.tail_file(file_path)

    assert output == "".join(lines[-10:])


def test_n_zero_returns_empty(tmp_path: Path) -> None:
    file_path = tmp_path / "sample.txt"
    write_text(file_path, "a\nb\nc\n")

    assert tail_command.tail_file(file_path, 0) == ""


def test_file_with_no_trailing_newline(tmp_path: Path) -> None:
    file_path = tmp_path / "sample.txt"
    write_text(file_path, "a\nb\nc")

    output = tail_command.tail_file(file_path, 2)

    assert output == "b\nc"


def test_n_larger_than_file_lines_returns_whole_file(tmp_path: Path) -> None:
    file_path = tmp_path / "sample.txt"
    original = "alpha\nbeta\ngamma\n"
    write_text(file_path, original)

    output = tail_command.tail_file(file_path, 100)

    assert output == original


def test_large_n_uses_backward_scan_path(tmp_path: Path) -> None:
    file_path = tmp_path / "sample.txt"
    lines = [f"item-{i}\n" for i in range(1, 6001)]
    write_text(file_path, "".join(lines))

    output = tail_command.tail_file(file_path, 3000)

    assert output == "".join(lines[-3000:])


def test_parse_args_rejects_negative_n() -> None:
    with pytest.raises(SystemExit):
        tail_command.parse_args(["-n", "-2", "sample.txt"])


def test_run_returns_error_for_missing_file(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = tail_command.run(["missing.txt"])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "cannot open" in captured.err
