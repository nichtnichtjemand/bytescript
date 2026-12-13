from pathlib import Path

from . import read
from .tokenclass import Token

SINGLE_CHARS = {
    "=": "SET",
    "(": "STARTBRACKET",
    ")": "ENDBRACKET",
    "+": "PLUS",
    "-": "MINUS",
    "*": "MUL",
    "/": "DIV",
    "!": "NOT",
}
KEYWORDS = {
    "print": "PRINT",
    "False": "FALSE",
    "True": "TRUE",
    "and": "AND",
    "or": "OR",
    "not": "NOT",
}


def tokenize(path: Path) -> list[Token]:
    code = read.read_file(path)
    tokens = []
    i = 0
    line = 1

    while i < len(code):
        char = code[i]

        if char.isspace():
            if char == "\n":
                line += 1
            i += 1
            continue

        if char == "#":
            while i < len(code) and code[i] != "\n":
                i += 1
            continue

        if char == '"':
            i += 1
            start = i
            while i < len(code) and code[i] != '"':
                i += 1
            tokens.append(Token("STRING", code[start:i], line))
            i += 1
            continue

        if char.isdigit() or (
            char == "-" and i + 1 < len(code) and code[i + 1].isdigit()
        ):
            start = i
            i += 1
            while i < len(code) and code[i].isdigit():
                i += 1
            tokens.append(Token("INT", code[start:i], line))
            continue

        if char.isalpha() or char == "_":
            start = i
            while i < len(code) and (code[i].isalnum() or code[i] == "_"):
                i += 1
            word = code[start:i]
            kind = KEYWORDS.get(word, "NAME")

            tokens.append(Token(kind, word, line))
            continue

        if char in SINGLE_CHARS:
            tokens.append(Token(SINGLE_CHARS[char], char, line))
            i += 1
            continue

        tokens.append(Token("UNKNOWN", char, line))
        i += 1

    return tokens
