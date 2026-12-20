from pathlib import Path

from . import builtins, errors, lexer, parser, tokenclass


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
            case "if":
                self._if(command)
            case "while":
                self._while(command)
            case "definefunction":
                self._define_function(command)
            case "callfunction":
                self._call_function(command)
            case "use":
                self._use(command)
            case "return":
                value = self._evaluate_term(command["value"]["value"])
                raise ReturnSignal(value)
            case _:
                try:
                    builtins.eval_call(self, command)
                except errors.FunctionNotBuiltin:
                    raise errors.InterpreterError(f"Unknown command: {command['type']}")

    def run(self):
        ast = self.ast
        for command in ast:
            self._run_command(command)

    def _set(self, command):
        var_name = command["content"][0]
        value = self._evaluate_term(command["content"][1]["value"])
        self.scopes[-1][var_name] = value

    def _evaluate_term(self, tokens: list):
        term_parts = []
        token = tokenclass.Token("UNKNOWN", "UNKNOWN")

        if len(tokens) == 1 and not isinstance(tokens[0], dict):
            tok = tokens[0]
            if tok.token_type == "NAME":
                for scope in reversed(self.scopes):
                    if tok.content in scope:
                        return scope[tok.content]
                raise errors.InterpreterError(
                    f"Variable '{tok.content}' is not defined.", tok
                )

        for item in tokens:
            if isinstance(item, dict):
                if item.get("type") == "callfunction":
                    result = self._call_function(item)
                    term_parts.append(repr(result))
                    term_parts.append(" ")
                    continue
                raise errors.InterpreterError(f"Unknown term node: {item.get('type')}")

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
        self.functions[name] = {
            "params": params,
            "content": content,
            "context": self.functions,
        }

    def _call_function(self, command):
        try:
            return builtins.eval_call(self, command)
        except errors.FunctionNotBuiltin:
            pass

        name = command["name"]
        if name not in self.functions:
            raise errors.InterpreterError(f"Function '{name}' is not defined.")

        func_def = self.functions[name]
        param_names = func_def["params"]
        call_args = command["args"]

        if len(call_args) > len(param_names):
            raise errors.InterpreterError(
                f"Function '{name}' takes {len(param_names)} arguments, but {len(call_args)} were given."
            )

        evaluated_args = {}
        pos_index = 0

        for arg in call_args:
            val = self._evaluate_term(arg["value"]["value"])
            arg_name = arg["name"]

            if arg_name is not None:
                if arg_name not in param_names:
                    raise errors.InterpreterError(
                        f"Function '{name}' got an unexpected keyword argument '{arg_name}'."
                    )
                if arg_name in evaluated_args:
                    raise errors.InterpreterError(
                        f"Function '{name}' got multiple values for argument '{arg_name}'."
                    )
                evaluated_args[arg_name] = val
            else:
                if pos_index >= len(param_names):
                    raise errors.InterpreterError(
                        f"Function '{name}' takes {len(param_names)} positional arguments."
                    )
                target_param = param_names[pos_index]
                if target_param in evaluated_args:
                    raise errors.InterpreterError(
                        f"Function '{name}' got multiple values for argument '{target_param}'."
                    )
                evaluated_args[target_param] = val
                pos_index += 1

        missing = [p for p in param_names if p not in evaluated_args]
        if missing:
            raise errors.InterpreterError(
                f"Function '{name}' missing required argument(s): {', '.join(missing)}."
            )

        self.scopes.append(evaluated_args)
        previous_functions = self.functions
        self.functions = func_def.get("context", self.functions)

        try:
            for ast_command in func_def["content"]:
                self._run_command(ast_command)
        except ReturnSignal as return_signal:
            return return_signal.value
        finally:
            self.functions = previous_functions
            self.scopes.pop()

    def _use(self, command):
        name = command["name"]
        try:
            tokens = lexer.tokenize(Path(f"{name}.by"))
        except FileNotFoundError:
            tokens = lexer.tokenize(Path(f"stdlib/{name}/main.by"))
        p = parser.Parser(tokens)
        ast = p.parse()
        i = self.__class__(ast, quiet=self.quiet)
        i.run()
        for func_name, func_def in i.functions.items():
            self.functions[f"{name}.{func_name}"] = func_def


class ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value
