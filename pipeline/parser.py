from . import tokenclass


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def _current(self) -> tokenclass.Token | None:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def eat(self, expected: list | str):
        token = self._current()
        if token and (token.token_type in expected):
            self.pos += 1
            return token
        token_type = token.token_type if token else "None"
        raise SyntaxError(f"Unexpected type, expected: {expected}, found: {token_type}")

    def parse(self):
        ast = []

        while self._current() is not None:
            token = self._current()
            token_type = token.token_type if token else None
            match token_type:
                case "PRINT":
                    ast.append(self._parse_print())
                case "NAME":
                    ast.append(self._parse_assign())
                case _:
                    raise SyntaxError(f"Unknown token type: {token_type}")

        return ast

    def _parse_print(self):
        self.eat("PRINT")
        self.eat("STARTBRACKET")
        content = self._parse_term(end_tokens=["ENDBRACKET"])
        self.eat("ENDBRACKET")
        return {"type": "print", "content": content}

    def _parse_assign(self):
        name = self.eat("NAME").content
        self.eat("SET")
        content = self._parse_term()
        return {"type": "set", "content": [name, content]}

    def _parse_term(self, end_tokens=None):
        tokens = [self.eat(["INT", "NAME", "STRING"])]
        operators = ["PLUS", "MINUS", "MUL", "DIV"]

        while True:
            current = self._current()
            if current is None or current.token_type not in operators:
                break
            if end_tokens and current.token_type in end_tokens:
                break
            tokens.append(self.eat(operators))
            tokens.append(self.eat(["INT", "NAME", "STRING"]))

        return {"type": "term", "value": tokens}
