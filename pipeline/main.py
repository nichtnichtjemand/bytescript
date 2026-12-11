from pathlib import Path

import lexer
import parser as p

tokens = lexer.tokenize(Path("testfile.by"))

parser = p.Parser(tokens)

parser.parse()
