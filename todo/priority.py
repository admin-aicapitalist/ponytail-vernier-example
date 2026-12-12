import re

_MARKS = re.compile(r"(?<!!)(!{1,3})$")


def split_priority(title):
    """Return (clean_title, priority 0-3) from trailing `!`, `!!` or `!!!`."""
    title = title.rstrip()
    m = _MARKS.search(title)
    if not m:
        return title, 0
    return title[: m.start()].rstrip(), len(m.group(1))
