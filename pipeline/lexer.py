import shlex
from pathlib import Path

import read


def tokenize(path: Path):
    file = read.read_file(path)
    tokens = []

    for line in file.splitlines():
        processed_tokens = tokenize_line(line)
        if processed_tokens == []:
            pass
        tokens.extend(processed_tokens)

    return tokens


def tokenize_line(line: str):
    tokens = []
    line = line.strip()
    if "#" in line:
        line = str(line.split("#")[0])
    if line == "":
        return []

    tokens = shlex.split(line)

    return tokens


print(tokenize(Path("testfile.by")))
