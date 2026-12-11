import tokenclass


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
        content = self.eat(["STRING", "INT", "NAME"])
        if content.token_type == "NAME":
            final = {"type": "variable", "value": content.content}
        else:
            final = {"type": "string", "value": content.content}

        self.eat("ENDBRACKET")
        return {"type": "print", "content": final}

    def _parse_assign(self):
        name = self.eat("NAME").content
        self.eat("SET")
        value = self.eat(["STRING", "INT"]).content
        return {"type": "set", "content": [name, value]}
