import re
import enum

class TokenType(enum.Enum):
    # Keywords
    INSERT = "INSERT"
    INTO = "INTO"
    RUNTIME = "Runtime"
    VALUES = "VALUES"
    UPDATE = "UPDATE"
    SET = "SET"
    WHERE = "WHERE"
    AND = "AND"
    SELECT = "SELECT"
    PRINT = "PRINT"
    WHILE = "WHILE"
    EXISTS = "EXISTS"
    FROM = "FROM"
    BEGIN = "BEGIN"
    END = "END"
    CREATE = "CREATE"
    PROCEDURE = "PROCEDURE"
    EXEC = "EXEC"

    # Data Types
    TYPE_INT = "INT"
    TYPE_FLOAT = "FLOAT"
    TYPE_VARCHAR = "VARCHAR"
    TYPE_BOOLEAN = "BOOLEAN"

    # Operators
    ASSIGN = "="
    EQ = "=="
    NEQ = "!="
    LT = "<"
    GT = ">"
    LTE = "<="
    GTE = ">="
    PLUS = "+"
    MINUS = "-"
    MUL = "*"
    DIV = "/"

    # Separators
    LPAREN = "("
    RPAREN = ")"
    COMMA = ","
    SEMI = ";"

    # Literals and Identifiers
    IDENTIFIER = "IDENTIFIER"
    NUMBER = "NUMBER"
    STRING = "STRING"
    EOF = "EOF"


# Ordered list of token definitions for regex matching
TOKEN_RULES = [
    # Multi-character Operators (must be before single char operators)
    ("EQ", r"=="),
    ("NEQ", r"!="),
    ("LTE", r"<="),
    ("GTE", r">="),
    
    # Single-character Operators
    ("ASSIGN", r"="),
    ("LT", r"<"),
    ("GT", r">"),
    ("PLUS", r"\+"),
    ("MINUS", r"-"),
    ("MUL", r"\*"),
    ("DIV", r"/"),
    
    # Separators
    ("LPAREN", r"\("),
    ("RPAREN", r"\)"),
    ("COMMA", r","),
    ("SEMI", r";"),
    
    # Literals
    ("NUMBER", r"\d+(\.\d+)?"),
    ("STRING", r"\"[^\"]*\"|\'[^\']*\'"),
    
    # Identifiers and Keywords
    # Identifier regex handles keywords too, which will be differentiated in lexing
    ("IDENTIFIER", r"[a-zA-Z_][a-zA-Z0-9_]*"),
    
    # Whitespace (to be ignored)
    ("WHITESPACE", r"\s+"),
]

KEYWORDS = {
    "INSERT": TokenType.INSERT,
    "INTO": TokenType.INTO,
    "Runtime": TokenType.RUNTIME,
    "VALUES": TokenType.VALUES,
    "UPDATE": TokenType.UPDATE,
    "SET": TokenType.SET,
    "WHERE": TokenType.WHERE,
    "AND": TokenType.AND,
    "SELECT": TokenType.SELECT,
    "PRINT": TokenType.PRINT,
    "WHILE": TokenType.WHILE,
    "EXISTS": TokenType.EXISTS,
    "FROM": TokenType.FROM,
    "BEGIN": TokenType.BEGIN,
    "END": TokenType.END,
    "CREATE": TokenType.CREATE,
    "PROCEDURE": TokenType.PROCEDURE,
    "EXEC": TokenType.EXEC,
    "INT": TokenType.TYPE_INT,
    "FLOAT": TokenType.TYPE_FLOAT,
    "VARCHAR": TokenType.TYPE_VARCHAR,
    "BOOLEAN": TokenType.TYPE_BOOLEAN,
}

class Token:
    def __init__(self, type: TokenType, value: str, line: int, column: int):
        self.type = type
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Token({self.type.name}, '{self.value}', line {self.line})"

class LexicalError(Exception):
    def __init__(self, message, line, column):
        super().__init__(f"Lexical Error at line {line}, col {column}: {message}")

class Lexer:
    def __init__(self, source_code: str):
        self.source_code = source_code
        self.pos = 0
        self.line = 1
        self.column = 1
        
        # Compile a master regular expression
        parts = []
        for name, pattern in TOKEN_RULES:
            parts.append(f"(?P<{name}>{pattern})")
        self.master_regex = re.compile("|".join(parts))

    def get_next_token(self) -> Token:
        if self.pos >= len(self.source_code):
            return Token(TokenType.EOF, "", self.line, self.column)
            
        match = self.master_regex.match(self.source_code, self.pos)
        
        if match:
            kind = match.lastgroup
            value = match.group(kind)
            
            start_pos = self.pos
            self.pos = match.end()
            
            # Update line and column
            # Note: For simplicity, assuming multi-line comments/strings might alter this if added,
            # but right now just standard string tracking
            newlines = value.count('\n')
            if newlines > 0:
                self.line += newlines
                self.column = len(value) - value.rfind('\n')
            else:
                self.column += len(value)
                
            if kind == "WHITESPACE":
                return self.get_next_token()
                
            if kind == "IDENTIFIER":
                # Check if it's a keyword
                if value in KEYWORDS:
                    return Token(KEYWORDS[value], value, self.line, self.column - len(value))
                else:
                    return Token(TokenType.IDENTIFIER, value, self.line, self.column - len(value))
            
            if kind == "STRING":
                # Strip quotes
                str_val = value[1:-1]
                return Token(TokenType.STRING, str_val, self.line, self.column - len(value))
                
            token_type = TokenType[kind]
            return Token(token_type, value, self.line, self.column - len(value))
            
        else:
            # Handle error
            char = self.source_code[self.pos]
            raise LexicalError(f"Unexpected character '{char}'", self.line, self.column)

    def tokenize(self):
        tokens = []
        while True:
            token = self.get_next_token()
            tokens.append(token)
            if token.type == TokenType.EOF:
                break
        return tokens
