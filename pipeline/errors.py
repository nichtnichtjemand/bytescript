from . import tokenclass


class LangError(Exception):
    def __init__(self, message: str, token: tokenclass.Token | None = None):
        self.message = message
        self.token = token
        super().__init__(self.format_error())

    def format_error(self):
        return self.message


class ParserError(LangError):
    pass


class LexerError(LangError):
    pass


class InterpreterError(LangError):
    pass
