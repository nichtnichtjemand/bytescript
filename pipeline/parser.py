from . import errors, tokenclass

ALL_TOKENS = [
    "SET",
    "STARTBRACKET",
    "ENDBRACKET",
    "PLUS",
    "MINUS",
    "MUL",
    "DIV",
    "NOT",
    "STARTBRACE",
    "ENDBRACE",
    "PRINT",
    "FALSE",
    "TRUE",
    "AND",
    "OR",
    "INPUT",
    "STR",
    "INT",
    "IF",
    "ELSE",
    "NEWLINE",
    "STRING",
    "NAME",
    "UNKNOWN",
    "IS",
    "GREATER",
    "LESS",
    "GREATER_EQ",
    "LESS_EQ",
    "WHILE",
]


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def _current(self) -> tokenclass.Token | None:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def eat(self, expected: list | str):
        if isinstance(expected, str):
            expected = [expected]
        token = self._current()
        if token and (token.token_type in expected):
            self.pos += 1
            return token
        token_type = token.token_type if token else "None"
        self._parse_token_error(expected, token_type)

    def parse(self, stop_at=None):
        ast = []

        while self._current() is not None:
            token = self._current()
            token_type = token.token_type if token else None
            if token_type == stop_at:
                break
            if token_type == "NEWLINE":
                self.eat("NEWLINE")
                continue
            match token_type:
                case "PRINT":
                    ast.append(self._parse_print())
                case "INPUT":
                    ast.append(self._parse_input())
                case "NAME":
                    ast.append(self._parse_name())
                case "IF":
                    ast.append(self._parse_if())
                case "WHILE":
                    ast.append(self._parse_while())
                case "FUNCTION":
                    ast.append(self._parse_function())
                case "None":
                    break
                case _:
                    raise errors.ParserError(f"Unknown token: {token}", token)

        return ast

    def _parse_print(self):
        self.eat("PRINT")
        self.eat("STARTBRACKET")

        content = self._parse_term(end_tokens=["ENDBRACKET"])
        self.eat("ENDBRACKET")
        return {"type": "print", "content": content}

    def _parse_name(self):
        name = self.eat("NAME").content
        current = self._current()
        assert current
        current = current.token_type
        match current:
            case "SET":
                return self._parse_assign(name)
            case "STARTBRACKET":
                return self._parse_function_call(name)

    def _parse_assign(self, name):
        expression = self.eat(["SET", "STARTBRACKET"])

        if expression.token_type == "STARTBRACKET":
            content = self._parse_term(end_tokens="ENDBRACKET")
            self.eat("ENDBRACKET")
        else:
            content = self._parse_term()

        return {"type": "set", "content": [name, content]}

    def _parse_term(self, end_tokens=None):
        types = [
            "INT",
            "NAME",
            "STRING",
            "TRUE",
            "FALSE",
            "STARTBRACKET",
            "ENDBRACKET",
            "PLUS",
            "MINUS",
            "MUL",
            "DIV",
            "AND",
            "OR",
            "NOT",
            "INPUT",
            "STR",
            "INT",
            "IS",
            "GREATER",
            "LESS",
            "GREATER_EQ",
            "LESS_EQ",
            "NOT_IS",
            "DIV",
        ]
        tokens = []

        open = 0

        while True:
            current = self._current()
            if current is None or current.token_type not in types:
                break
            if current.token_type == "STARTBRACKET":
                open += 1
            if end_tokens and current.token_type in end_tokens and open == 0:
                break
            if current.token_type == "ENDBRACKET":
                open -= 1
            if current.token_type == "INPUT":
                tokens.append(self._parse_input())
                continue
            tokens.append(self.eat(types))

        return {"type": "term", "value": tokens}

    def _parse_token_error(self, expected, found):
        if expected == "ENDBRACKET" and found == "None":
            raise errors.ParserError("Bracket not closed.")
        raise errors.ParserError(f"Expected {expected}, got {found}", self._current())

    def _parse_input(self):
        self.eat("INPUT")
        self.eat("STARTBRACKET")
        content = self._parse_term(end_tokens=["ENDBRACKET"])
        self.eat("ENDBRACKET")
        return {"type": "input", "value": content}

    def _parse_if(self):
        self.eat("IF")
        condition = self._parse_term()
        self.eat("STARTBRACE")

        body = self.parse(stop_at="ENDBRACE")
        self.eat("ENDBRACE")

        else_body = None

        self._eat_newlines()

        next_token = self._current()

        if next_token and next_token.token_type == "ELSE":
            self.eat("ELSE")
            self.eat("STARTBRACE")
            else_body = self.parse(stop_at="ENDBRACE")
            self.eat("ENDBRACE")

        return {
            "type": "if",
            "condition": condition,
            "value": body,
            "else": else_body,
        }

    def _parse_while(self):
        self.eat("WHILE")
        condition = self._parse_term()
        self.eat("STARTBRACE")
        body = self.parse(stop_at="ENDBRACE")
        self.eat("ENDBRACE")
        return {"type": "while", "condition": condition, "value": body}

    def _eat_newlines(self):
        while True:
            token = self._current()
            if not token:
                return
            if token.token_type == "NEWLINE":
                self.eat("NEWLINE")
            else:
                return

    def _parse_function(self):
        self.eat("FUNCTION")
        name = self.eat("NAME").content
        self.eat("STARTBRACKET")
        params = []

        while True:
            token = self._current()
            if not token:
                raise errors.ParserError("Function Parsing: Missing token")
            if token.token_type != "NAME":
                break
            param = self.eat("NAME")
            params.append(param.content)
            token = self._current()
            if not token:
                raise errors.ParserError("Function Parsing: Missing token")
            if token.token_type == "ENDBRACKET":
                self.eat("ENDBRACKET")
                break
            self.eat("COMMA")

        self.eat("STARTBRACE")
        body = self.parse(stop_at="ENDBRACE")
        self.eat("ENDBRACE")

        return {
            "type": "definefunction",
            "name": name,
            "params": params,
            "content": body,
        }

    def _parse_function_call(self, name):
        self.eat("STARTBRACKET")
        params = {}
        while self._current() and self._current().token_type != "ENDBRACKET":  # type: ignore
            param = self.eat("NAME").content
            self.eat("SET")
            value = self._parse_term(end_tokens=["COMMA", "ENDBRACKET"])
            params[param] = value

            if self._current() and self._current().token_type == "COMMA":  # type: ignore
                self.eat("COMMA")
            else:
                break

        self.eat("ENDBRACKET")
        return {"type": "callfunction", "name": name, "params": params}
