from pathlib import Path


def read_file(path: Path):
    with open(path, mode="r", encoding="utf-8") as file:
        content = file.read()
    return content
