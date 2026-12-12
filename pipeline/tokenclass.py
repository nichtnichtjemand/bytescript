class Token:
    def __init__(self, token_type: str, content: str, line: int = 0):
        self.token_type = token_type
        self.content = content
        self.line = line

    def __str__(self):
        return f"[{self.token_type}] {self.content}"

    def __repr__(self) -> str:
        return f"[{self.token_type}] {self.content}"
