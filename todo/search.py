import re
import unicodedata


def _fold(text):
    """Lowercase and drop accents, so 'Café' becomes 'cafe'."""
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c)).casefold()


def search(todos, query):
    """Todos whose title contains every word of the query, best match first, then by id.

    A word matches anywhere in the title; a whole-word match ranks above a partial one.
    An empty query finds nothing.
    """
    words = re.findall(r"\w+", _fold(query))
    if not words:
        return []
    matches = []
    for todo in todos:
        title = _fold(todo["title"])
        if all(w in title for w in words):
            tokens = set(re.findall(r"\w+", title))
            rank = sum(w in tokens for w in words)
            matches.append((-rank, todo["id"], todo))
    return [todo for _, _, todo in sorted(matches, key=lambda m: m[:2])]
