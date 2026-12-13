import pipeline.interpreter as i
import pipeline.lexer as l
import pipeline.parser as p


def test_string(capsys):
    output = _run_code('print("Hello from test")', capsys=capsys)

    assert output == "Hello from test\n"


def test_variable(capsys):
    output = _run_code(
        'testvariable="Hello from test"\nprint(testvariable)', capsys=capsys
    )

    assert output == "Hello from test\n"


def test_booleans(capsys):
    output = _run_code(
        "testvariable=True and False\nprint(testvariable)", capsys=capsys
    )

    assert output == "False\n"


def test_complex_booleans(capsys):
    output = _run_code(
        "testvariable=(True and True) and (((False or True)))\nprint(testvariable)",
        capsys=capsys,
    )

    assert output == "True\n"


def test_expressions(capsys):
    output = _run_code("testvariable=5+4+6/3*7\nprint(testvariable)", capsys=capsys)

    assert output == "23.0\n"


def _run_code(code, capsys):
    tokens = l.tokenize(code=code)
    parser = p.Parser(tokens)
    ast = parser.parse()
    interpreter = i.Interpreter(ast)
    interpreter.run()

    captured = capsys.readouterr()
    return captured.out
