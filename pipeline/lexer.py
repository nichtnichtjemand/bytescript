import re
import shlex
from pathlib import Path

import read
from tokenclass import Token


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
    line = line.strip()
    if "#" in line:
        line = str(line.split("#")[0])
    if line == "":
        return []

    line = line.replace("(", " ( ")
    line = line.replace(")", " ) ")
    line = line.replace('"', ' " ')

    while "  " in line:
        line = line.replace("  ", " ")

    tokens = shlex.split(line, posix=False)

    final_tokens = []

    for token in tokens:
        final_tokens.append(tokenize_token(token))

    return final_tokens


def tokenize_token(token: str):
    match token:
        case "=":
            return Token("SET", token)
        case token if token.startswith('"'):
            new_token = token.replace('"', "")
            return Token("STRING", new_token)
        case token if re.fullmatch(r"^-?\d+$", token):
            return Token("INT", token)
        case "print":
            return Token("PRINT", token)
        case "(":
            return Token("STARTBRACKET", token)
        case ")":
            return Token("ENDBRACKET", token)
        case token if re.fullmatch(r"^[a-zA-Z0-9]+$", token):
            return Token("NAME", token)

        case _:
            return Token("UNKNOWN", token)
