import re

_MARKS = re.compile(r"(?<!!)(!{1,3})$")


def split_priority(title):
    """Return (clean_title, priority 0-3) from trailing `!`, `!!` or `!!!`."""
    m = _MARKS.search(title.rstrip())
    if not m:
        return title, 0
    return title.rstrip()[: m.start()].rstrip(), len(m.group(1))
