class Interpreter:
    def __init__(self, ast: list):
        self.ast = ast
        self.variables = {}

    def run(self):
        ast = self.ast
        for command in ast:
            match command["type"]:
                case "set":
                    self._set(command)
                case "print":
                    self._print(command)
                case _:
                    raise SyntaxError(f"Unknown command: {command['type']}")

    def _set(self, command):
        self.variables[command["content"][0]] = command["content"][1]

    def _print(self, command):
        content = self._get_content(command)
        print(content)

    def _get_content(self, command):
        type = command["content"]["type"]
        value = command["content"]["value"]

        match type:
            case "string" | "int":
                return value
            case "variable":
                return self.variables[value]
