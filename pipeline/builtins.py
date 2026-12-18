import sys
import time

import keyboard

from . import errors

BUILTINS = {
    "print": lambda args: print(*args),
    "input": lambda args: input(args[0] if args else ""),
    "sleep": lambda args: time.sleep(args[0]),
    "is_key_pressed": lambda args: keyboard.is_pressed(args[0]),
    "exit": lambda args: sys.exit(args),
}


def eval_call(interpreter, command):
    evaluated_args = [
        interpreter._evaluate_term(arg["value"]["value"]) for arg in command["args"]
    ]

    func_name = command["name"]
    if func_name in BUILTINS:
        return BUILTINS[func_name](evaluated_args)

    raise errors.FunctionNotBuiltin()
