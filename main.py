import sys
import os
from lexer import Lexer, LexicalError
from parser import Parser, ParseError
from semantic import SemanticAnalyzer, SemanticError
from codegen import CodeGenerator

def compile_querylang(source_code, output_file=None, execute=False):
    try:
        # Phase 1: Lexical Analysis
        lexer = Lexer(source_code)
        tokens = lexer.tokenize()
        
        # Phase 2: Syntax Analysis (Parsing / AST Generation)
        parser = Parser(tokens)
        ast = parser.parse()
        
        # Phase 3 & 4: Semantic Analysis & Symbol Table Validation
        semantic_analyzer = SemanticAnalyzer()
        semantic_analyzer.analyze(ast)
        
        # Phase 5: Code Generation
        codegen = CodeGenerator()
        python_code = codegen.generate(ast)
        
        # Output handling
        if output_file:
            with open(output_file, 'w') as f:
                f.write(python_code)
            print(f"Compilation successful! Output saved to {output_file}")
            
        if execute:
            print("--- Executing Generated Code ---")
            # Create an empty namespace for execution to simulate global scope
            exec_namespace = {}
            exec(python_code, exec_namespace)
            print("--------------------------------")
            
        return python_code
        
    except LexicalError as e:
        print(f"Compilation Failed: {e}")
    except ParseError as e:
        print(f"Compilation Failed: {e}")
    except SemanticError as e:
        print(f"Compilation Failed: {e}")
    except Exception as e:
        print(f"Unexpected Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python main.py <source_file.ql> [--run]")
        sys.exit(1)
        
    input_file = sys.argv[1]
    execute_flag = "--run" in sys.argv
    
    if not os.path.exists(input_file):
        print(f"Error: File '{input_file}' not found.")
        sys.exit(1)
        
    with open(input_file, 'r') as f:
        source_code = f.read()
        
    output_file = input_file.replace(".ql", ".py")
    
    compile_querylang(source_code, output_file=output_file, execute=execute_flag)
