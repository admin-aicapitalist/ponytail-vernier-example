import argparse
import json
import os
import sys


def _path():
    return os.environ.get("TODO_FILE", "todos.json")


def _load():
    try:
        with open(_path()) as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def _save(todos):
    tmp = _path() + ".tmp"
    with open(tmp, "w") as f:
        json.dump(todos, f)
    os.replace(tmp, _path())  # a crash mid-write must not empty the real file


def main(argv=None):
    p = argparse.ArgumentParser(prog="todo")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("add").add_argument("title")
    sub.add_parser("list")
    for name in ("done", "rm"):
        sub.add_parser(name).add_argument("id", type=int)
    args = p.parse_args(argv)

    todos = _load()
    if args.cmd == "add":
        todo = {"id": max((t["id"] for t in todos), default=0) + 1, "title": args.title, "done": False}
        todos.append(todo)
        print(f"added {todo['id']}")
    elif args.cmd == "list":
        for t in todos:
            print(f"{t['id']} [{'x' if t['done'] else ' '}] {t['title']}")
        return 0
    else:
        match = [t for t in todos if t["id"] == args.id]
        if not match:
            print(f"no todo with id {args.id}", file=sys.stderr)
            return 1
        if args.cmd == "done":
            match[0]["done"] = True
        else:
            todos.remove(match[0])
    _save(todos)
    return 0


if __name__ == "__main__":
    sys.exit(main())
