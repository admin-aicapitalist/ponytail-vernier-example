from todo.search import search


def ids(found):
    return [t["id"] for t in found]


def test_every_word_must_match():
    todos = [{"id": 1, "title": "buy milk"}, {"id": 2, "title": "buy bread"}]
    assert ids(search(todos, "buy milk")) == [1]


def test_case_and_accents_ignored():
    todos = [{"id": 1, "title": "Meet at Café"}]
    assert ids(search(todos, "cafe")) == [1]
    assert ids(search(todos, "CAFÉ")) == [1]


def test_partial_word_matches():
    todos = [{"id": 1, "title": "buy milk"}]
    assert ids(search(todos, "mil")) == [1]


def test_whole_word_before_partial():
    todos = [{"id": 1, "title": "buying"}, {"id": 2, "title": "buy milk"}]
    assert ids(search(todos, "buy")) == [2, 1]


def test_more_whole_words_before_fewer():
    todos = [{"id": 1, "title": "buy eggs"}, {"id": 2, "title": "buy milk eggs"}]
    assert ids(search(todos, "milk eggs")) == [2]
    assert ids(search(todos, "buy eggs")) == [1, 2]


def test_ties_ordered_by_id():
    todos = [{"id": 5, "title": "call mom"}, {"id": 3, "title": "call dad"}]
    assert ids(search(todos, "call")) == [3, 5]


def test_empty_or_unmatched_query_finds_nothing():
    todos = [{"id": 1, "title": "buy milk"}]
    assert search(todos, "") == []
    assert search(todos, "   ") == []
    assert search(todos, "pizza") == []
