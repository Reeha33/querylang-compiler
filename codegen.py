from ast_nodes import *

class CodeGenerator:
    def __init__(self):
        self.code = []
        self.indent_level = 0

    def get_indent(self):
        return "    " * self.indent_level

    def add_line(self, line):
        self.code.append(self.get_indent() + line)

    def generate(self, node):
        self.visit(node)
        return "\n".join(self.code)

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
        val = self.visit(node.value_expr)
        self.add_line(f"{node.identifier} = {val}")

    def visit_UpdateNode(self, node):
        val = self.visit(node.value_expr)
        
        if node.condition:
            cond = self.visit(node.condition)
            self.add_line(f"if {cond}:")
            self.indent_level += 1
            self.add_line(f"{node.identifier} = {val}")
            self.indent_level -= 1
        else:
            self.add_line(f"{node.identifier} = {val}")

    def visit_SelectNode(self, node):
        expr_str = self.visit(node.print_expr)
        if node.condition:
            cond = self.visit(node.condition)
            self.add_line(f"if {cond}:")
            self.indent_level += 1
            self.add_line(f"print({expr_str})")
            self.indent_level -= 1
        else:
            self.add_line(f"print({expr_str})")

    def visit_LoopNode(self, node):
        cond = self.visit(node.condition)
        self.add_line(f"while {cond}:")
        self.indent_level += 1
        
        for stmt in node.statements:
            self.visit(stmt)
            
        self.indent_level -= 1

    def visit_ConditionNode(self, node):
        right = self.visit(node.right_expr)
        return f"{node.left_id} {node.op} {right}"

    def visit_BinOpNode(self, node):
        left = self.visit(node.left)
        right = self.visit(node.right)
        return f"({left} {node.op} {right})"

    def visit_IdentifierNode(self, node):
        return node.name

    def visit_NumberNode(self, node):
        return str(node.value)

    def visit_StringNode(self, node):
        # We need to ensure the string is quoted correctly in Python
        return f'"{node.value}"'
