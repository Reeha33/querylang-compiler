# QueryLang Compiler

A compiler, written in Python, for **QueryLang** (also called Reefam SQL): a small programming language with SQL-style syntax. Variables are declared with `INSERT`, changed with `UPDATE`, printed with `SELECT PRINT` and looped over with `WHILE EXISTS`. The compiler translates `.ql` programs into Python.

It was built as a Compiler Construction course project and includes a command-line tool and a web interface.

## Example

QueryLang source:

```sql
INSERT INTO Runtime (Id, Type) VALUES (n, INT, 5);
INSERT INTO Runtime (Id, Type) VALUES (fact, INT, 1);

WHILE EXISTS (SELECT FROM Runtime WHERE n > 1) BEGIN
    UPDATE Runtime SET Val = fact * n WHERE Id = fact;
    UPDATE Runtime SET Val = n - 1 WHERE Id = n;
END;

SELECT PRINT(fact);
```

Generated Python:

```python
n = 5
fact = 1
while n > 1:
    fact = (fact * n)
    n = (n - 1)
print(fact)
```

Output: `120`

## Getting started

You need Python 3. The command-line compiler has no other dependencies.

```bash
git clone https://github.com/Reeha33/querylang-compiler.git
cd querylang-compiler
```

### Command line

Compile a program. This writes the generated Python next to the source file, here `samples/factorial.py`:

```bash
python main.py samples/factorial.ql
```

Compile and run it:

```bash
python main.py samples/factorial.ql --run
```

### Web interface

The web interface uses Flask:

```bash
pip install -r gui/requirements.txt
python gui/app.py
```

Then open <http://localhost:5000>.

The server runs in debug mode and executes the programs it receives, so use it only on your own computer.

## Language overview

| Purpose | Syntax |
| --- | --- |
| Declare a variable | `INSERT INTO Runtime (Id, Type) VALUES (x, INT, 10);` |
| Assign a value | `UPDATE Runtime SET Val = x + 1 WHERE Id = x;` |
| Assign conditionally | `UPDATE Runtime SET Val = a WHERE Id = max AND a > b;` |
| Print | `SELECT PRINT(x);` |
| Print conditionally | `SELECT PRINT(x) WHERE x > 5;` |
| Loop | `WHILE EXISTS (SELECT FROM Runtime WHERE x > 0) BEGIN ... END;` |

- **Types:** `INT`, `FLOAT` and `VARCHAR`. An `INT` value can be assigned to a `FLOAT` variable.
- **Arithmetic:** `+`, `-`, `*`, `/` and parentheses
- **Comparisons:** `==`, `!=`, `<`, `>`, `<=`, `>=`
- Keywords are case-sensitive.

## How it works

| Phase | File | What it does |
| --- | --- | --- |
| Lexical analysis | `lexer.py` | Splits the source into tokens |
| Syntax analysis | `parser.py`, `ast_nodes.py` | Builds an abstract syntax tree using recursive descent |
| Semantic analysis | `semantic.py` | Checks types, undeclared variables and duplicate declarations with a symbol table |
| Code generation | `codegen.py` | Produces Python code from the tree |

`main.py` runs these phases from the command line, and `gui/app.py` runs them for the web interface. Example programs are in `samples/`.

## Current limitations

- `BOOLEAN` is recognised as a type, but there are no boolean literals yet.
- `CREATE`, `PROCEDURE` and `EXEC` are reserved words but are not implemented.
- Comments and negative number literals are not supported. Use `0 - 5` instead of `-5`.
