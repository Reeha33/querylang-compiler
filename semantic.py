from ast_nodes import *

class SemanticError(Exception):
    def __init__(self, message):
        super().__init__(f"Semantic Error: {message}")

class SymbolTable:
    def __init__(self):
        self.table = {}

    def declare(self, identifier, data_type):
        if identifier in self.table:
            raise SemanticError(f"Duplicate declaration of identifier '{identifier}'")
        self.table[identifier] = data_type

    def lookup(self, identifier):
        if identifier not in self.table:
            raise SemanticError(f"Undeclared identifier '{identifier}'")
        return self.table[identifier]

class SemanticAnalyzer:
    def __init__(self):
        self.symbol_table = SymbolTable()

    def analyze(self, node):
        self.visit(node)

    def visit(self, node):
        method_name = f'visit_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        raise Exception(f'No visit_{type(node).__name__} method')

    def visit_ProgramNode(self, node):
        for stmt in node.statements:
            self.visit(stmt)

    def visit_InsertNode(self, node):
        # Type checking for insertion
        expr_type = self.visit(node.value_expr)
        
        # We need to ensure expr_type matches node.data_type
        # Mapping Reefam SQL types to Python types for simplification, 
        # but expr_type will return 'INT', 'FLOAT', 'VARCHAR', 'BOOLEAN'
        
        if node.data_type != expr_type:
            # allow INT -> FLOAT promotion implicitly or just enforce strict
            if not (node.data_type == "FLOAT" and expr_type == "INT"):
                raise SemanticError(f"Type mismatch: cannot assign {expr_type} to {node.data_type}")
                
        self.symbol_table.declare(node.identifier, node.data_type)

    def visit_UpdateNode(self, node):
        var_type = self.symbol_table.lookup(node.identifier)
        expr_type = self.visit(node.value_expr)
        
        if var_type != expr_type:
            if not (var_type == "FLOAT" and expr_type == "INT"):
                raise SemanticError(f"Type mismatch: cannot assign {expr_type} to {var_type}")
                
        if node.condition:
            self.visit(node.condition)

    def visit_SelectNode(self, node):
        self.visit(node.print_expr)
        if node.condition:
            self.visit(node.condition)

    def visit_LoopNode(self, node):
        self.visit(node.condition)
        for stmt in node.statements:
            self.visit(stmt)

    def visit_ConditionNode(self, node):
        left_type = self.symbol_table.lookup(node.left_id)
        right_type = self.visit(node.right_expr)
        
        # Ensure comparability
        if left_type != right_type:
             if not ((left_type in ("INT", "FLOAT")) and (right_type in ("INT", "FLOAT"))):
                 raise SemanticError(f"Type mismatch in condition: cannot compare {left_type} with {right_type}")

    def visit_BinOpNode(self, node):
        left_type = self.visit(node.left)
        right_type = self.visit(node.right)
        
        if left_type not in ("INT", "FLOAT") or right_type not in ("INT", "FLOAT"):
            raise SemanticError(f"Type mismatch: Operator {node.op} requires numeric operands, got {left_type} and {right_type}")
            
        if left_type == "FLOAT" or right_type == "FLOAT":
            return "FLOAT"
        return "INT"

    def visit_IdentifierNode(self, node):
        return self.symbol_table.lookup(node.name)

    def visit_NumberNode(self, node):
        if isinstance(node.value, float):
            return "FLOAT"
        return "INT"

    def visit_StringNode(self, node):
        return "VARCHAR"
