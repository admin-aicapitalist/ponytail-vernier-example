import pytest

from todo.cli import main


@pytest.fixture(autouse=True)
def todo_file(tmp_path, monkeypatch):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))


def test_add_list_done_rm(capsys):
    assert main(["add", "milk"]) == 0
    assert main(["add", "eggs"]) == 0
    assert main(["done", "1"]) == 0
    capsys.readouterr()
    main(["list"])
    assert capsys.readouterr().out == "1 [x] milk\n2 [ ] eggs\n"
    assert main(["rm", "1"]) == 0
    main(["list"])
    assert capsys.readouterr().out == "2 [ ] eggs\n"


def test_add_after_rm_uses_max_plus_one(capsys):
    main(["add", "a"])
    main(["add", "b"])
    main(["rm", "2"])
    capsys.readouterr()
    main(["add", "c"])
    assert capsys.readouterr().out == "added 2\n"


@pytest.mark.parametrize("cmd", ["done", "rm"])
def test_unknown_id(cmd, capsys):
    assert main([cmd, "9"]) == 1
    assert "9" in capsys.readouterr().err
