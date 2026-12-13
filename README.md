# Bytescript
A programming language!

## Build interpreter
```
pyinstaller --onefile main.py --name bytescript --icon icon.ico
```
## Use the interpreter
You can:
1. Drag and drop a .by file onto the .exe
2. Start the .exe with a file path as parameter: `uv run main.py testfile.by`

## Example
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
```
You can try too what it is capable of!

## Contributing
Feel free to create issues or PRs when finding a bug or something else, every contribution is appreciated!