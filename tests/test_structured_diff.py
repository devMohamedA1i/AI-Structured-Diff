import pytest

from ai_structured_diff import DiffApplyError, apply_diff, check_diff, parse_diff
from ai_structured_diff.cli import main

DIFF = """<<<<<<< SEARCH\nold line\n=======\nnew line\n>>>>>>> REPLACE"""


def test_parse():
    b = parse_diff(DIFF)
    assert len(b) == 1 and b[0].replace == "new line"


def test_apply_exact():
    assert apply_diff("old line\nkeep", DIFF) == "new line\nkeep"


def test_apply_fuzzy_whitespace():
    assert apply_diff("old line   \nkeep", DIFF) == "new line\nkeep"


def test_missing_block_rolls_back():
    bad = "<<<<<<< SEARCH\nmissing\n=======\nx\n>>>>>>> REPLACE"
    with pytest.raises(DiffApplyError):
        apply_diff("old line", DIFF + "\n" + bad)


def test_check():
    assert check_diff("old line", DIFF)["ok"] is True
    assert check_diff("nope", DIFF)["ok"] is False


def test_cli_apply(tmp_path):
    target = tmp_path / "a.txt"
    target.write_text("old line")
    diff = tmp_path / "d.txt"
    diff.write_text(DIFF)
    assert main(["apply", str(target), "--diff", str(diff)]) == 0
    assert target.read_text() == "new line"


def test_cli_check_failure(tmp_path, capsys):
    target = tmp_path / "a.txt"
    target.write_text("nope")
    diff = tmp_path / "d.txt"
    diff.write_text(DIFF)
    assert main(["check", str(target), "--diff", str(diff), "--json"]) == 1
    assert '"ok": false' in capsys.readouterr().out
