import pytest

from todo.priority import split_priority


@pytest.mark.parametrize(
    "title, expected",
    [
        ("Buy milk", ("Buy milk", 0)),
        ("Buy milk  ", ("Buy milk", 0)),
        ("Buy milk!", ("Buy milk", 1)),
        ("Buy milk !!", ("Buy milk", 2)),
        ("Buy milk!!!", ("Buy milk", 3)),
        ("Buy milk!!!  ", ("Buy milk", 3)),
        ("Hi!there", ("Hi!there", 0)),
        ("Wow!!!", ("Wow", 3)),
        ("Wow!!!!", ("Wow!!!!", 0)),
        ("!!!", ("", 3)),
        ("", ("", 0)),
    ],
)
def test_split_priority(title, expected):
    assert split_priority(title) == expected
