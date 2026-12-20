from . import tokenclass


class LangError(Exception):
    def __init__(self, message: str, token: tokenclass.Token | None = None):
        self.message = message
        self.token = token
        super().__init__(self.format_error())
        self.token = token

    def format_error(self):
        if self.token:
            line = self.token.line
            return f"[Line {line}] {self.message}"
        return self.message


class ParserError(LangError):
    pass


class LexerError(LangError):
    pass


class InterpreterError(LangError):
    pass


class FunctionNotBuiltin(Exception):
    pass


class ArgumentError(InterpreterError):
    pass
