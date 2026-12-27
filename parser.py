from lexer import TokenType, Token
from ast_nodes import *

class ParseError(Exception):
    def __init__(self, message, token):
        super().__init__(f"Syntax Error at line {token.line}, col {token.column}: {message} (found '{token.value}')")

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.current_token = self.tokens[self.pos] if self.tokens else None

    def advance(self):
        self.pos += 1
        if self.pos < len(self.tokens):
            self.current_token = self.tokens[self.pos]
        else:
            self.current_token = Token(TokenType.EOF, "", -1, -1)

    def match(self, expected_type):
        if self.current_token.type == expected_type:
            self.advance()
        else:
            raise ParseError(f"Expected {expected_type.name}", self.current_token)

    def parse(self):
        statements = self.parse_stmt_list()
        if self.current_token.type != TokenType.EOF:
            raise ParseError("Unexpected tokens at end of program", self.current_token)
        return ProgramNode(statements)

    def parse_stmt_list(self):
        statements = []
        while self.current_token.type not in (TokenType.EOF, TokenType.END):
            statements.append(self.parse_statement())
        return statements

    def parse_statement(self):
        if self.current_token.type == TokenType.INSERT:
            return self.parse_insert_stmt()
        elif self.current_token.type == TokenType.UPDATE:
            return self.parse_update_stmt()
        elif self.current_token.type == TokenType.SELECT:
            return self.parse_select_stmt()
        elif self.current_token.type == TokenType.WHILE:
            return self.parse_loop_stmt()
        # Skipping PROCEDURE and EXEC for now unless explicitly needed, but they are in grammar.
        # Can be added here.
        else:
            raise ParseError("Expected statement (INSERT, UPDATE, SELECT, WHILE)", self.current_token)

    def parse_insert_stmt(self):
        self.match(TokenType.INSERT)
        self.match(TokenType.INTO)
        self.match(TokenType.RUNTIME)
        self.match(TokenType.LPAREN)
        # Assuming literal "Id" and "Type" are identifiers, or we can just parse Identifier
        if self.current_token.value == "Id":
            self.advance()
        else:
            raise ParseError("Expected 'Id'", self.current_token)
        self.match(TokenType.COMMA)
        if self.current_token.value == "Type":
            self.advance()
        else:
            raise ParseError("Expected 'Type'", self.current_token)
        self.match(TokenType.RPAREN)
        self.match(TokenType.VALUES)
        self.match(TokenType.LPAREN)
        
        # Identifier
        if self.current_token.type == TokenType.IDENTIFIER:
            identifier = self.current_token.value
            self.advance()
        else:
            raise ParseError("Expected identifier", self.current_token)
            
        self.match(TokenType.COMMA)
        
        # DataType
        if self.current_token.type in (TokenType.TYPE_INT, TokenType.TYPE_FLOAT, TokenType.TYPE_VARCHAR, TokenType.TYPE_BOOLEAN):
            data_type = self.current_token.type.name.replace("TYPE_", "")
            self.advance()
        else:
            raise ParseError("Expected data type (INT, FLOAT, VARCHAR, BOOLEAN)", self.current_token)
            
        self.match(TokenType.COMMA)
        
        # Expr
        value_expr = self.parse_expr()
        
        self.match(TokenType.RPAREN)
        self.match(TokenType.SEMI)
        
        return InsertNode(identifier, data_type, value_expr)

    def parse_update_stmt(self):
        self.match(TokenType.UPDATE)
        self.match(TokenType.RUNTIME)
        self.match(TokenType.SET)
        if self.current_token.value == "Val":
            self.advance()
        else:
            raise ParseError("Expected 'Val'", self.current_token)
            
        self.match(TokenType.ASSIGN)
        value_expr = self.parse_expr()
        
        self.match(TokenType.WHERE)
        if self.current_token.value == "Id":
            self.advance()
        else:
            raise ParseError("Expected 'Id'", self.current_token)
            
        self.match(TokenType.ASSIGN)
        if self.current_token.type == TokenType.IDENTIFIER:
            identifier = self.current_token.value
            self.advance()
        else:
            raise ParseError("Expected identifier", self.current_token)
            
        condition = None
        if self.current_token.type == TokenType.AND:
            self.advance()
            condition = self.parse_condition()
            
        self.match(TokenType.SEMI)
        
        return UpdateNode(identifier, value_expr, condition)

    def parse_select_stmt(self):
        self.match(TokenType.SELECT)
        self.match(TokenType.PRINT)
        self.match(TokenType.LPAREN)
        
        print_expr = self.parse_expr()
        
        self.match(TokenType.RPAREN)
        
        condition = None
        if self.current_token.type == TokenType.WHERE:
            self.advance()
            condition = self.parse_condition()
            
        self.match(TokenType.SEMI)
        
        return SelectNode(print_expr, condition)

    def parse_loop_stmt(self):
        self.match(TokenType.WHILE)
        self.match(TokenType.EXISTS)
        self.match(TokenType.LPAREN)
        self.match(TokenType.SELECT)
        self.match(TokenType.FROM)
        self.match(TokenType.RUNTIME)
        self.match(TokenType.WHERE)
        
        condition = self.parse_condition()
        
        self.match(TokenType.RPAREN)
        self.match(TokenType.BEGIN)
        
        statements = self.parse_stmt_list()
        
        self.match(TokenType.END)
        self.match(TokenType.SEMI)
        
        return LoopNode(condition, statements)

    def parse_condition(self):
        # Condition ::= Identifier RelOp Expr
        if self.current_token.type == TokenType.IDENTIFIER:
            left_id = self.current_token.value
            self.advance()
        else:
            raise ParseError("Expected identifier for condition", self.current_token)
            
        if self.current_token.type in (TokenType.EQ, TokenType.NEQ, TokenType.LT, TokenType.GT, TokenType.LTE, TokenType.GTE):
            op = self.current_token.value
            self.advance()
        else:
            raise ParseError("Expected relational operator", self.current_token)
            
        right_expr = self.parse_expr()
        
        return ConditionNode(left_id, op, right_expr)

    def parse_expr(self):
        # Expr ::= Term (("+" | "-") Term)*
        node = self.parse_term()
        
        while self.current_token.type in (TokenType.PLUS, TokenType.MINUS):
            op = self.current_token.value
            self.advance()
            right = self.parse_term()
            node = BinOpNode(node, op, right)
            
        return node

    def parse_term(self):
        # Term ::= Factor (("*" | "/") Factor)*
        node = self.parse_factor()
        
        while self.current_token.type in (TokenType.MUL, TokenType.DIV):
            op = self.current_token.value
            self.advance()
            right = self.parse_factor()
            node = BinOpNode(node, op, right)
            
        return node

    def parse_factor(self):
        # Factor ::= Identifier | Number | StringLiteral | "(" Expr ")"
        token = self.current_token
        if token.type == TokenType.IDENTIFIER:
            self.advance()
            return IdentifierNode(token.value)
        elif token.type == TokenType.NUMBER:
            self.advance()
            # Try to parse as int or float
            if "." in token.value:
                val = float(token.value)
            else:
                val = int(token.value)
            return NumberNode(val)
        elif token.type == TokenType.STRING:
            self.advance()
            return StringNode(token.value)
        elif token.type == TokenType.LPAREN:
            self.advance()
            node = self.parse_expr()
            self.match(TokenType.RPAREN)
            return node
        else:
            raise ParseError("Expected factor (Identifier, Number, String, or '(' Expr ')')", token)
