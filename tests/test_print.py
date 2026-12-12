from pathlib import Path

import pipeline.interpreter as i
import pipeline.lexer as l
import pipeline.parser as p


def test_string(capsys):
    tokens = l.tokenize(Path("tests/testfiles/testfile1.by"))
    parser = p.Parser(tokens)
    ast = parser.parse()
    interpreter = i.Interpreter(ast)
    interpreter.run()

    captured = capsys.readouterr()
    assert captured.out == "Hello from testfile1\n"


def test_variable(capsys):
    tokens = l.tokenize(Path("tests/testfiles/testfile2.by"))
    parser = p.Parser(tokens)
    ast = parser.parse()
    interpreter = i.Interpreter(ast)
    interpreter.run()

    captured = capsys.readouterr()
    assert captured.out == "Hello from testfile2\n"
