import argparse
import ctypes
import sys
import winreg
from ctypes import wintypes
from pathlib import Path

from pipeline import interpreter, lexer, parser

VERSION = "0.6.0"


def main():
    pause = True

    set_console_icon()

    arg_parser = argparse.ArgumentParser(
        description="ByteScript Interpreter: Tokenizes, parses and runs .by ByteScript files\nLook at the code here: https://github.com/nichtnichtjemand/bytescript.\nMade by nichtnichtjemand.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    arg_parser.add_argument(
        "file",
        nargs="?",
        type=Path,
        help="Path to the .by file to run.",
    )
    arg_parser.add_argument(
        "--registerfileextension",
        action="store_true",
        help="Register .by file association in the Windows Registry.",
    )
    arg_parser.add_argument(
        "--nopause",
        action="store_true",
        help="Don't pause with input() when program ends.",
    )
    arg_parser.add_argument(
        "--version",
        "-v",
        dest="version",
        action="store_true",
        help="Show the installed version.",
    )
    arg_parser.add_argument(
        "--errors",
        action="store_true",
        help="Shows directly raw errors instead of parsing them.",
    )
    arg_parser.add_argument(
        "--logs",
        action="store_true",
        help="Logs tokens and AST to the console.",
    )

    args = arg_parser.parse_args()

    if args.nopause:
        pause = False

    if args.version:
        print(VERSION)
        if pause:
            input("Press enter to exit...")
        return

    if args.registerfileextension:
        register_file_association()
        if pause:
            input("Press enter to exit...")
        return

    if args.file:
        if not args.file.is_file():
            print("Path is not a valid file.")
            if pause:
                input("Press enter to exit...")
            return

        def run():
            tokens = lexer.tokenize(args.file)
            if args.logs:
                print("\033[91mTokens: " + str(tokens) + "\033[0m")
            p = parser.Parser(tokens)
            ast = p.parse()
            if args.logs:
                print("\033[91mAST: " + str(ast) + "\033[0m")
            i = interpreter.Interpreter(ast)
            i.run()

        if args.errors:
            run()
        else:
            try:
                tokens = lexer.tokenize(args.file)
                p = parser.Parser(tokens)
                ast = p.parse()
                i = interpreter.Interpreter(ast)
                i.run()
            except Exception as e:  # noqa: BLE001
                print(f"\033[1;31m{e.__class__.__name__}\033[0m: {e}", file=sys.stderr)

    else:
        print("Please drag and drop a .by file onto this executable to run it.")

    if pause:
        input("Press enter to exit...")


def register_file_association():
    if not getattr(sys, "frozen", False):
        print("Skipped registry registration (not running as a frozen executable).")
        return

    exe_path = sys.executable

    try:
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\.by") as key:
            winreg.SetValue(key, "", winreg.REG_SZ, "ByteScript.File")

        with winreg.CreateKey(
            winreg.HKEY_CURRENT_USER, r"Software\Classes\ByteScript.File"
        ) as key:
            winreg.SetValue(key, "", winreg.REG_SZ, "ByteScript Source File")

        with winreg.CreateKey(
            winreg.HKEY_CURRENT_USER, r"Software\Classes\ByteScript.File\DefaultIcon"
        ) as key:
            winreg.SetValue(key, "", winreg.REG_SZ, f'"{exe_path}",0')

        with winreg.CreateKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Classes\ByteScript.File\shell\open\command",
        ) as key:
            winreg.SetValue(key, "", winreg.REG_SZ, f'"{exe_path}" "%1"')

        ctypes.windll.shell32.SHChangeNotify(0x08000000, 0x0000, None, None)

        print("Successfully registered .by file association in the Windows Registry.")

    except Exception as e:  # noqa: BLE001
        print(f"Error while registering in Registry: {e}")


def set_console_icon() -> None:
    if sys.platform != "win32" or not getattr(sys, "frozen", False):
        return

    try:
        kernel32 = ctypes.windll.kernel32
        user32 = ctypes.windll.user32

        kernel32.GetConsoleWindow.restype = wintypes.HWND
        kernel32.GetModuleHandleW.argtypes = [ctypes.c_wchar_p]
        kernel32.GetModuleHandleW.restype = wintypes.HMODULE

        user32.LoadIconW.argtypes = [wintypes.HINSTANCE, ctypes.c_wchar_p]
        user32.LoadIconW.restype = wintypes.HICON
        user32.SendMessageW.argtypes = [
            wintypes.HWND,
            wintypes.UINT,
            wintypes.WPARAM,
            wintypes.LPARAM,
        ]
        user32.SendMessageW.restype = wintypes.LPARAM

        hwnd = kernel32.GetConsoleWindow()
        if not hwnd:
            return

        hinstance = kernel32.GetModuleHandleW(None)

        hicon = None
        for res_id in (1, 101):
            res_ptr = ctypes.cast(ctypes.c_void_p(res_id), ctypes.c_wchar_p)
            hicon = user32.LoadIconW(hinstance, res_ptr)
            if hicon:
                break

        if hicon:
            WM_SETICON = 0x0080
            ICON_SMALL = 0
            ICON_BIG = 1
            user32.SendMessageW(hwnd, WM_SETICON, ICON_SMALL, hicon)
            user32.SendMessageW(hwnd, WM_SETICON, ICON_BIG, hicon)
    except Exception:  # noqa: BLE001, S110
        pass


if __name__ == "__main__":
    main()
