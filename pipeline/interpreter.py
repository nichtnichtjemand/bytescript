from . import errors, tokenclass


class Interpreter:
    def __init__(self, ast: list, quiet: bool = False):
        self.ast = ast
        self.scopes = [{}]
        self.functions = {}
        self.quiet = quiet

    def _run_command(self, command):
        match command["type"]:
            case "set":
                self._set(command)
            case "print":
                self._print(command)
            case "input":
                self._input(command)
            case "if":
                self._if(command)
            case "while":
                self._while(command)
            case "definefunction":
                self._define_function(command)
            case "callfunction":
                self._call_function(command)
            case _:
                raise errors.InterpreterError(f"Unknown command: {command['type']}")

    def run(self):
        ast = self.ast
        for command in ast:
            self._run_command(command)

    def _set(self, command):
        var_name = command["content"][0]
        value = self._evaluate_term(command["content"][1]["value"])
        self.scopes[-1][var_name] = value

    def _print(self, command):
        content = self._evaluate_term(command["content"]["value"])
        if not self.quiet:
            print(content)

    def _input(self, command):
        content = self._evaluate_term(command["value"]["value"])
        return input(content)

    def _evaluate_term(self, tokens: list[tokenclass.Token]):
        term_parts = []
        token = tokenclass.Token("UNKNOWN", "UNKNOWN")

        for item in tokens:
            if isinstance(item, dict) and item.get("type") == "input":
                user_input = self._input(item)
                term_parts.append(repr(user_input))
                term_parts.append(" ")
                continue

            token = item
            if token.token_type == "NAME":
                for scope in reversed(self.scopes):
                    if token.content in scope:
                        term_parts.append(repr(scope[token.content]))
                        break
                else:
                    raise errors.InterpreterError(
                        f"Variable '{token.content}' is not defined.", token
                    )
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

        if not term_parts:
            return ""

        try:
            return eval("".join(term_parts))
        except TypeError as e:
            raise errors.InterpreterError(f"TypeError: {e}", token)

    def _if(self, command):
        parsed_condition = command["condition"]
        content = command["value"]
        condition = self._evaluate_term(parsed_condition["value"])
        if condition:
            for entry in content:
                self._run_command(command=entry)
        else:
            if not command.get("else"):
                return
            content = command["else"]
            for entry in content:
                self._run_command(command=entry)

    def _while(self, command):
        parsed_condition = command["condition"]
        content = command["value"]

        while self._evaluate_term(parsed_condition["value"]):
            for entry in content:
                self._run_command(entry)

    def _define_function(self, command):
        name = command["name"]
        params = command["params"]
        content = command["content"]
        self.functions[name] = {"params": params, "content": content}

    def _call_function(self, command):
        name = command["name"]
        if name not in self.functions:
            raise errors.InterpreterError(f"Function '{name}' is not defined.")

        func_def = self.functions[name]
        params = command["params"]

        evaluated_args = {}
        for param_name, param_term in params.items():
            evaluated_args[param_name] = self._evaluate_term(param_term["value"])

        self.scopes.append({})

        try:
            for param_name, val in evaluated_args.items():
                self.scopes[-1][param_name] = val

            for ast_command in func_def["content"]:
                self._run_command(ast_command)
        finally:
            self.scopes.pop()


class ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value
