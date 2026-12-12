from pathlib import Path

import interpreter as i
import lexer as l
import parser as p

tokens = l.tokenize(Path("testfile.by"))

parser = p.Parser(tokens)

ast = parser.parse()


interpreter = i.Interpreter(ast)

interpreter.run()
