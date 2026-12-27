import sys
import os
import io
import json
import contextlib

# Add the parent project directory to path so we can import the compiler modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from flask import Flask, request, jsonify, send_from_directory
from lexer import Lexer, LexicalError
from parser import Parser, ParseError
from semantic import SemanticAnalyzer, SemanticError
from codegen import CodeGenerator

app = Flask(__name__, static_folder='.', static_url_path='')


def ast_to_dict(node):
    """Recursively convert an AST node to a JSON-serializable dictionary."""
    node_type = type(node).__name__

    if node_type == 'ProgramNode':
        return {
            'type': 'Program',
            'children': [ast_to_dict(s) for s in node.statements]
        }
    elif node_type == 'InsertNode':
        return {
            'type': 'Insert (Variable Declaration)',
            'identifier': node.identifier,
            'data_type': node.data_type,
            'value': ast_to_dict(node.value_expr)
        }
    elif node_type == 'UpdateNode':
        d = {
            'type': 'Update (Assignment)',
            'identifier': node.identifier,
            'value': ast_to_dict(node.value_expr)
        }
        if node.condition:
            d['condition'] = ast_to_dict(node.condition)
        return d
    elif node_type == 'SelectNode':
        d = {
            'type': 'Select (Print)',
            'expression': ast_to_dict(node.print_expr)
        }
        if node.condition:
            d['condition'] = ast_to_dict(node.condition)
        return d
    elif node_type == 'LoopNode':
        return {
            'type': 'While Loop',
            'condition': ast_to_dict(node.condition),
            'body': [ast_to_dict(s) for s in node.statements]
        }
    elif node_type == 'ConditionNode':
        return {
            'type': 'Condition',
            'left': node.left_id,
            'operator': node.op,
            'right': ast_to_dict(node.right_expr)
        }
    elif node_type == 'BinOpNode':
        return {
            'type': 'BinaryOp',
            'operator': node.op,
            'left': ast_to_dict(node.left),
            'right': ast_to_dict(node.right)
        }
    elif node_type == 'IdentifierNode':
        return {'type': 'Identifier', 'name': node.name}
    elif node_type == 'NumberNode':
        return {'type': 'Number', 'value': node.value}
    elif node_type == 'StringNode':
        return {'type': 'String', 'value': node.value}
    else:
        return {'type': node_type}


@app.route('/')
def index():
    return send_from_directory('.', 'index.html')


@app.route('/compile', methods=['POST'])
def compile_code():
    data = request.get_json()
    source_code = data.get('source', '')

    result = {
        'success': False,
        'phase': None,
        'tokens': [],
        'ast': None,
        'python_code': None,
        'output': None,
        'error': None,
        'symbol_table': {}
    }

    # Phase 1: Lexical Analysis
    try:
        lexer = Lexer(source_code)
        tokens = lexer.tokenize()
        result['tokens'] = [
            {
                'type': token.type.name,
                'value': token.value,
                'line': token.line,
                'column': token.column
            }
            for token in tokens if token.type.name != 'EOF'
        ]
        result['phase'] = 'lexer'
    except LexicalError as e:
        result['error'] = {'phase': 'Lexical Analysis', 'message': str(e)}
        return jsonify(result)

    # Phase 2: Parsing
    try:
        parser = Parser(tokens)
        ast = parser.parse()
        result['ast'] = ast_to_dict(ast)
        result['phase'] = 'parser'
    except ParseError as e:
        result['error'] = {'phase': 'Syntax Analysis', 'message': str(e)}
        return jsonify(result)

    # Phase 3: Semantic Analysis
    try:
        semantic_analyzer = SemanticAnalyzer()
        semantic_analyzer.analyze(ast)
        result['symbol_table'] = semantic_analyzer.symbol_table.table
        result['phase'] = 'semantic'
    except SemanticError as e:
        result['error'] = {'phase': 'Semantic Analysis', 'message': str(e)}
        return jsonify(result)

    # Phase 4: Code Generation
    try:
        codegen = CodeGenerator()
        python_code = codegen.generate(ast)
        result['python_code'] = python_code
        result['phase'] = 'codegen'
    except Exception as e:
        result['error'] = {'phase': 'Code Generation', 'message': str(e)}
        return jsonify(result)

    result['success'] = True
    return jsonify(result)


@app.route('/run', methods=['POST'])
def run_code():
    data = request.get_json()
    source_code = data.get('source', '')

    result = {
        'success': False,
        'phase': None,
        'tokens': [],
        'ast': None,
        'python_code': None,
        'output': None,
        'error': None,
        'symbol_table': {}
    }

    # Full pipeline
    try:
        # Lexer
        lexer = Lexer(source_code)
        tokens = lexer.tokenize()
        result['tokens'] = [
            {
                'type': token.type.name,
                'value': token.value,
                'line': token.line,
                'column': token.column
            }
            for token in tokens if token.type.name != 'EOF'
        ]
        result['phase'] = 'lexer'

        # Parser
        parser = Parser(tokens)
        ast = parser.parse()
        result['ast'] = ast_to_dict(ast)
        result['phase'] = 'parser'

        # Semantic
        semantic_analyzer = SemanticAnalyzer()
        semantic_analyzer.analyze(ast)
        result['symbol_table'] = semantic_analyzer.symbol_table.table
        result['phase'] = 'semantic'

        # Codegen
        codegen = CodeGenerator()
        python_code = codegen.generate(ast)
        result['python_code'] = python_code
        result['phase'] = 'codegen'

        # Execute
        stdout_capture = io.StringIO()
        exec_namespace = {}
        with contextlib.redirect_stdout(stdout_capture):
            exec(python_code, exec_namespace)
        result['output'] = stdout_capture.getvalue()
        result['phase'] = 'execute'
        result['success'] = True

    except LexicalError as e:
        result['error'] = {'phase': 'Lexical Analysis', 'message': str(e)}
    except ParseError as e:
        result['error'] = {'phase': 'Syntax Analysis', 'message': str(e)}
    except SemanticError as e:
        result['error'] = {'phase': 'Semantic Analysis', 'message': str(e)}
    except Exception as e:
        result['error'] = {'phase': result.get('phase', 'Unknown'), 'message': str(e)}

    return jsonify(result)


if __name__ == '__main__':
    print("Reefam SQL Compiler Studio running at http://localhost:5000")
    app.run(debug=True, port=5000)
