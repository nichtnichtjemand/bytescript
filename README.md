# Bytescript
A programming language!

## Requirements
- Pyinstaller if you want to create a build
- uv: [Install here](https://docs.astral.sh/uv/getting-started/installation/)

## Build interpreter
```bash
pyinstaller --onefile main.py --name bytescript --icon icon.ico
```
## Use the interpreter
You can:
1. Drag and drop a .by file onto the .exe
2. Start the .exe with a file path as parameter: `.\bytescript.exe testfile.by`
3. Run `main.py` with the path as parameter: `uv run main.py testfile.by`

## Parameters
These parameters are available:
- `-h` / `--help`: Shows overview about available parameters
- `-v` / `--version`: Shows installed version
- `--nopause`: Doesn't use input() when program ends
- `--registerfileextension`: Registers .by in Windows Registry so it opens the interpreter automatically when opening a .by file

## Syntax
```python
# This is a comment which gets ignored
# Define a variable
testvariable = "Hello world!"
# Print it
print(testvariable)
# Output: Hello world!

# Calculate
expression = 5 + 4 - 3 / 6 * (2 / 4)
print(expression)
# Output: 8.75

# Work with Booleans
boolean = (not True or False) or False or True
print(boolean)
# Output: True

# While loop
while True {
    print("Hello!")
}
# Condition
if True == True {
    print("True is True!")
}
else {
    print("True is not True!")
}

# Imports
use myscript # This is importing another file called myscript.by from the working directory and registering it's functions
myscript.myfunction("Hi!")

# Define a function
fn myfunction(arg1, arg2) {
    return arg1 + arg2
}

# Call a function
myfunction(2, 4)
```
Experiment and see what else it can do!

## Contributing
Feel free to create issues or PRs when finding a bug or something else, every contribution is appreciated!