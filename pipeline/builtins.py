import sys
import time

import keyboard

from . import errors


def _builtin_raise(args):
    raise errors.InterpreterError(args[0] if args else "")


BUILTINS = {
    "print": {"args": [1, 1], "code": lambda args: print(args[0])},
    "input": {"args": [0, 1], "code": lambda args: input(args[0] if args else "")},
    "sleep": {
        "args": [1, 1],
        "code": lambda args: time.sleep(args[0]),
    },
    "is_key_pressed": {
        "args": [1, 1],
        "code": lambda args: keyboard.is_pressed(args[0]),
    },
    "exit": {
        "args": [0, 1],
        "code": lambda args: sys.exit(args[0]) if args else sys.exit(),
    },
    "int": {"args": [1, 1], "code": lambda args: int(args[0])},
    "str": {"args": [1, 1], "code": lambda args: str(args[0])},
    "list": {"args": [0, 0], "code": list},
    "push": {"args": [2, 2], "code": lambda args: args[0].append(args[1])},
    "pop": {"args": [1, 1], "code": lambda args: args[0].pop()},
    "get": {"args": [2, 2], "code": lambda args: args[0][args[1]]},
    "set_at": {
        "args": [3, 3],
        "code": lambda args: args[0].__setitem__(args[1], args[2]),
    },
    "len": {"args": [1, 1], "code": lambda args: len(args[0])},
    "ord": {"args": [1, 1], "code": lambda args: ord(args[0])},
    "chr": {"args": [1, 1], "code": lambda args: chr(args[0])},
    "raise": {"args": [0, 1], "code": lambda args: _builtin_raise(args)},
}


def eval_call(interpreter, command):
    evaluated_args = [
        interpreter._evaluate_term(arg["value"]["value"]) for arg in command["args"]
    ]

    func_name = command["name"]
    if func_name in BUILTINS:
        if (
            BUILTINS[func_name]["args"][0]
            <= len(evaluated_args)
            <= BUILTINS[func_name]["args"][1]
        ):
            return BUILTINS[func_name]["code"](evaluated_args)
        else:
            min_args, max_args = BUILTINS[func_name]["args"]
            expected = (
                f"{min_args}" if min_args == max_args else f"{min_args}..{max_args}"
            )

            raise errors.ArgumentError(
                f"Wrong number of arguments (given {len(evaluated_args)}, expected {expected})"
            )

    raise errors.FunctionNotBuiltin()
