from pathlib import Path

import interpreter as i
import lexer
import parser as p

tokens = lexer.tokenize(Path("testfile.by"))

parser = p.Parser(tokens)

ast = parser.parse()


interpreter = i.Interpreter(ast)

interpreter.run()
