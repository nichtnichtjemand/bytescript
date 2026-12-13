from . import errors, tokenclass


class Interpreter:
    def __init__(self, ast: list, quiet: bool = False):
        self.ast = ast
        self.variables = {}
        self.quiet = quiet

    def run(self):
        ast = self.ast
        for command in ast:
            match command["type"]:
                case "set":
                    self._set(command)
                case "print":
                    self._print(command)
                case _:
                    raise errors.InterpreterError(f"Unknown command: {command['type']}")

    def _set(self, command):
        var_name = command["content"][0]
        value = self._evaluate_term(command["content"][1]["value"])
        self.variables[var_name] = value

    def _print(self, command):
        content = self._evaluate_term(command["content"]["value"])
        if not self.quiet:
            print(content)

    def _evaluate_term(self, tokens: list[tokenclass.Token]):
        term_parts = []
        token = tokenclass.Token("UNKNOWN", "UNKNOWN")
        for token in tokens:
            if token.token_type == "NAME":
                if token.content not in self.variables:
                    raise errors.InterpreterError(
                        f"Variable '{token.content}' is not defined.", token
                    )
                term_parts.append(repr(self.variables[token.content]))
            elif token.token_type == "STRING":
                term_parts.append(repr(token.content))
            elif token.token_type == "TRUE":
                term_parts.append("True")
            elif token.token_type == "FALSE":
                term_parts.append("False")
            elif token.token_type == "AND":
                term_parts.append("and")
            elif token.token_type == "OR":
                term_parts.append("or")
            elif token.token_type == "NOT":
                term_parts.append("not")
            else:
                term_parts.append(str(token.content))
            term_parts.append(" ")

        try:
            return eval("".join(term_parts))
        except TypeError as e:
            raise errors.InterpreterError(f"TypeError: {e}", token)
