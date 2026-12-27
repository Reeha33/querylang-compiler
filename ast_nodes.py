class ASTNode:
    pass

class ProgramNode(ASTNode):
    def __init__(self, statements):
        self.statements = statements

class InsertNode(ASTNode):
    def __init__(self, identifier, data_type, value_expr):
        self.identifier = identifier
        self.data_type = data_type
        self.value_expr = value_expr

class UpdateNode(ASTNode):
    def __init__(self, identifier, value_expr, condition=None):
        self.identifier = identifier
        self.value_expr = value_expr
        self.condition = condition

class SelectNode(ASTNode):
    def __init__(self, print_expr, condition=None):
        self.print_expr = print_expr
        self.condition = condition

class LoopNode(ASTNode):
    def __init__(self, condition, statements):
        self.condition = condition
        self.statements = statements

class ConditionNode(ASTNode):
    def __init__(self, left_id, op, right_expr):
        self.left_id = left_id
        self.op = op
        self.right_expr = right_expr

class BinOpNode(ASTNode):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right

class IdentifierNode(ASTNode):
    def __init__(self, name):
        self.name = name

class NumberNode(ASTNode):
    def __init__(self, value):
        self.value = value
        
class StringNode(ASTNode):
    def __init__(self, value):
        self.value = value
