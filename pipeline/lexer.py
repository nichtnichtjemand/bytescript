from pathlib import Path

from . import errors, read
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
    "{": "STARTBRACE",
    "}": "ENDBRACE",
}
KEYWORDS = {
    "print": "PRINT",
    "False": "FALSE",
    "True": "TRUE",
    "and": "AND",
    "or": "OR",
    "not": "NOT",
    "input": "INPUT",
    "if": "IF",
    "else": "ELSE",
    "==": "IS",
    "while": "WHILE",
}


def tokenize(path: Path | None = None, code: str | None = None) -> list[Token]:
    if not path and not code:
        raise errors.LexerError("Neither path nor code given")
    if path:
        code = read.read_file(path)
    tokens = []
    i = 0
    line = 1

    assert code is not None

    while i < len(code):
        char = code[i]

        if char.isspace():
            if char == "\n":
                tokens.append(Token("NEWLINE", "NEWLINE", line))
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

        if char == "=" and i + 1 < len(code) and code[i + 1] == "=":
            tokens.append(Token("IS", "==", line))
            i += 2
            continue

        if char in SINGLE_CHARS:
            tokens.append(Token(SINGLE_CHARS[char], char, line))
            i += 1
            continue

        tokens.append(Token("UNKNOWN", char, line))
        i += 1

    return tokens
