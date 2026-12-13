import pipeline.interpreter as i
import pipeline.lexer as l
import pipeline.parser as p


def test_string(capsys):
    tokens = l.tokenize(code='print("Hello from test")')
    parser = p.Parser(tokens)
    ast = parser.parse()
    interpreter = i.Interpreter(ast)
    interpreter.run()

    captured = capsys.readouterr()
    assert captured.out == "Hello from test\n"


def test_variable(capsys):
    tokens = l.tokenize(code='testvariable="Hello from test"\nprint(testvariable)')
    parser = p.Parser(tokens)
    ast = parser.parse()
    interpreter = i.Interpreter(ast)
    interpreter.run()

    captured = capsys.readouterr()
    assert captured.out == "Hello from test\n"


def test_booleans(capsys):
    tokens = l.tokenize(code="testvariable=True and False\nprint(testvariable)")
    parser = p.Parser(tokens)
    ast = parser.parse()
    interpreter = i.Interpreter(ast)
    interpreter.run()

    captured = capsys.readouterr()
    assert captured.out == "False\n"


def test_complex_booleans(capsys):
    tokens = l.tokenize(
        code="testvariable=(True and True) and (((False or True)))\nprint(testvariable)"
    )
    parser = p.Parser(tokens)
    ast = parser.parse()
    interpreter = i.Interpreter(ast)
    interpreter.run()

    captured = capsys.readouterr()
    assert captured.out == "True\n"


def test_expressions(capsys):
    tokens = l.tokenize(code="testvariable=5+4+6/3*7\nprint(testvariable)")
    parser = p.Parser(tokens)
    ast = parser.parse()
    interpreter = i.Interpreter(ast)
    interpreter.run()

    captured = capsys.readouterr()
    assert captured.out == "23.0\n"
