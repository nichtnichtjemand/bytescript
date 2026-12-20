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
    "FALSE",
    "TRUE",
    "AND",
    "OR",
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
    "USE",
    "DOT",
    "RETURN",
    "MODULO",
]


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def _current(self) -> tokenclass.Token:
        return self.tokens[self.pos]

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

        while True:
            try:
                token = self._current()
            except IndexError:
                break
            token_type = token.token_type if token else None
            if token_type == stop_at:
                break
            if token_type == "NEWLINE":
                self.eat("NEWLINE")
                continue
            match token_type:
                case "NAME":
                    ast.append(self._parse_name())
                case "IF":
                    ast.append(self._parse_if())
                case "WHILE":
                    ast.append(self._parse_while())
                case "FUNCTION":
                    ast.append(self._parse_function())
                case "USE":
                    ast.append(self._parse_use())
                case "RETURN":
                    ast.append(self._parse_return())
                case "None":
                    break
                case _:
                    raise errors.ParserError(f"Unknown token: {token}", token)

        return ast

    def _parse_name(self):
        name = self.eat("NAME").content
        current = self._current()
        assert current
        current = current.token_type
        match current:
            case "SET":
                return self._parse_assign(name)
            case "STARTBRACKET" | "DOT":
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
            "NAME",
            "STRING",
            "INT",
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
            "IS",
            "GREATER",
            "LESS",
            "GREATER_EQ",
            "LESS_EQ",
            "NOT_IS",
            "MODULO",
        ]
        callable_tokens = ["NAME"]
        tokens = []
        open = 0

        while True:
            current = self._current()
            if current is None or current.token_type not in types:
                break

            if (
                current.token_type in callable_tokens
                and (next_tok := self._peek())
                and next_tok.token_type in ["STARTBRACKET", "DOT"]
            ):
                func_name = self.eat(callable_tokens).content
                tokens.append(self._parse_function_call(func_name))
                continue

            if current.token_type == "STARTBRACKET":
                open += 1
            elif current.token_type == "ENDBRACKET":
                if open == 0:
                    break
                open -= 1
            elif end_tokens and current.token_type in end_tokens and open == 0:
                break

            tokens.append(self.eat(types))

        return {"type": "term", "value": tokens}

    def _parse_token_error(self, expected, found):
        if expected == "ENDBRACKET" and found == "None":
            raise errors.ParserError("Bracket not closed.")
        raise errors.ParserError(f"Expected {expected}, got {found}", self._current())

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

    def _peek(self, offset=1) -> tokenclass.Token | None:
        idx = self.pos + offset
        return self.tokens[idx] if idx < len(self.tokens) else None

    def _parse_function_call(self, name):
        if self._current().token_type == "STARTBRACKET":
            self.eat("STARTBRACKET")
        elif self._current().token_type == "DOT":
            self.eat("DOT")
            second_name = self.eat("NAME").content
            return self._parse_function_call(f"{name}.{second_name}")
        else:
            raise errors.ParserError(f"Unknown function call token: {self._current()}")
        args = []

        while (current := self._current()) and current.token_type != "ENDBRACKET":
            arg_name = None
            if (
                current.token_type == "NAME"
                and (next_tok := self._peek())
                and next_tok.token_type == "SET"
            ):
                arg_name = self.eat("NAME").content
                self.eat("SET")

            value = self._parse_term(end_tokens=["COMMA", "ENDBRACKET"])
            args.append({"name": arg_name, "value": value})

            if (after := self._current()) and after.token_type == "COMMA":
                self.eat("COMMA")
            else:
                break

        self.eat("ENDBRACKET")
        return {
            "type": "callfunction",
            "name": name,
            "args": args,
        }

    def _parse_use(self):
        self.eat("USE")
        name = self.eat("NAME").content
        return {"type": "use", "name": name}

    def _parse_return(self):
        self.eat("RETURN")
        term = self._parse_term()
        return {"type": "return", "value": term}
