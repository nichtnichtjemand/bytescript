import sys
import time
from pathlib import Path

from pipeline import interpreter, lexer, parser


def main():
    try:
        if len(sys.argv) > 1:
            path = sys.argv[1]
            print("Running: " + path)
            path = Path(path)
            if not path.is_file:
                print("File is not a valid file.")
                time.sleep(5)
            tokens = lexer.tokenize(path)
            print(tokens)
            p = parser.Parser(tokens)
            ast = p.parse()
            print(ast)
            i = interpreter.Interpreter(ast)
            i.run()

        else:
            print("Please drag and drop a .by file onto this executable to run it.")
            time.sleep(5)
    except Exception as e:  # noqa: BLE001
        print("An exception has occured: " + str(e))
        time.sleep(3)


if __name__ == "__main__":
    main()
