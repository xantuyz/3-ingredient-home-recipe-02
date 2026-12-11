"""Chocolate pot de creme, three ingredients, tastes expensive.

Writes the recipe as a single line of at most 160 characters to
<output_dir>/entry.txt. Standard library only. The output is
deterministic: the same bytes on every run, no reads, no network.
"""

import os
import sys

RECIPE = "Dark chocolate, heavy cream, egg yolks: bake at 325°F in a water bath until the centers tremble, then chill overnight for a silk-set custard."
LIMIT = 160
NAME = "entry.txt"


def recipe_bytes():
    text = RECIPE.strip()
    if len(text) < 1 or len(text) > LIMIT:
        raise ValueError("recipe line must be 1..160 characters")
    if any(ch in text for ch in "\r\n"):
        raise ValueError("recipe line must not contain a newline")
    return (text + "\n").encode("utf-8")


def save_recipe(directory):
    os.makedirs(directory, exist_ok=True)
    payload = recipe_bytes()
    target = os.path.join(directory, NAME)
    handle = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        os.fchmod(handle, 0o644)
        remaining = memoryview(payload)
        while remaining:
            sent = os.write(handle, remaining)
            remaining = remaining[sent:]
    finally:
        os.close(handle)
    info = os.stat(target)
    if info.st_mode & 0o777 != 0o644:
        raise OSError("entry.txt was not written with mode 0644")
    with open(target, "rb") as source:
        if source.read() != payload:
            raise OSError("entry.txt does not hold the recipe line")


def run(arguments):
    if len(arguments) > 1:
        directory = arguments[1]
    elif "MAKEFUN_OUTPUT_DIR" in os.environ:
        directory = os.environ["MAKEFUN_OUTPUT_DIR"]
    else:
        directory = "/output"
    save_recipe(directory)
    return 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv))
