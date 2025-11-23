#!/usr/bin/env python3
"""
Direct AST extraction implementation for MCP server
"""

import ast
import sys
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from collections import defaultdict


def _get_name(node):
    """Get name from AST node."""
    if isinstance(node, ast.Name):
        return node.id
    elif isinstance(node, ast.Attribute):
        return f"{_get_name(node.value)}.{node.attr}"
    return str(node)


def extract_symbols_from_file(file_path: str) -> Optional[Dict[str, Any]]:
    """Extract symbols from a single Python file using AST parsing."""
    try:
        # Handle relative paths from workspace directory
        if not os.path.isabs(file_path):
            # Assume paths are relative to workspace directory
            workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            file_path = os.path.join(workspace_dir, file_path)
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        tree = ast.parse(content, filename=file_path)
        
        # Extract basic symbols
        symbols = {
            'file': file_path,
            'classes': [],
            'functions': [],
            'imports': [],
            'variables': []
        }
        
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                class_info = {
                    'name': node.name,
                    'line': node.lineno,
                    'bases': [_get_name(base) for base in node.bases],
                    'methods': []
                }
                symbols['classes'].append(class_info)
                
                # Extract methods
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        method_info = {
                            'name': item.name,
                            'line': item.lineno,
                            'is_async': isinstance(item, ast.AsyncFunctionDef),
                            'arguments': [arg.arg for arg in item.args.args]
                        }
                        class_info['methods'].append(method_info)
                        
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                func_info = {
                    'name': node.name,
                    'line': node.lineno,
                    'is_async': isinstance(node, ast.AsyncFunctionDef),
                    'arguments': [arg.arg for arg in node.args.args]
                }
                symbols['functions'].append(func_info)
                
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    symbols['imports'].append({
                        'module': alias.name,
                        'alias': alias.asname,
                        'line': node.lineno
                    })
                    
            elif isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    symbols['imports'].append({
                        'module': node.module or '',
                        'name': alias.name,
                        'alias': alias.asname,
                        'line': node.lineno
                    })
        
        return symbols
        
    except SyntaxError as e:
        print(f"Syntax error in {file_path}: {e}", file=sys.stderr)
        return None
    except Exception as e:
        print(f"Error processing {file_path}: {e}", file=sys.stderr)
        return None


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python extract_ast_direct.py <file_path>", file=sys.stderr)
        sys.exit(1)
    
    file_path = sys.argv[1]
    result = extract_symbols_from_file(file_path)
    
    if result:
        # Print formatted results
        print(f"AST Analysis for: {result['file']}")
        print("=" * 50)
        
        if result['imports']:
            print(f"\nImports ({len(result['imports'])}):")
            for imp in result['imports']:
                if 'name' in imp:
                    print(f"  from {imp['module']} import {imp['name']} (line {imp['line']})")
                else:
                    print(f"  import {imp['module']} (line {imp['line']})")
        
        if result['classes']:
            print(f"\nClasses ({len(result['classes'])}):")
            for cls in result['classes']:
                bases_str = f"({', '.join(cls['bases'])})" if cls['bases'] else ""
                print(f"  class {cls['name']}{bases_str} (line {cls['line']})")
                
                if cls['methods']:
                    print(f"    Methods:")
                    for method in cls['methods']:
                        async_str = "async " if method['is_async'] else ""
                        args_str = ', '.join(method['arguments'])
                        print(f"      {async_str}def {method['name']}({args_str}) (line {method['line']})")
        
        if result['functions']:
            print(f"\nFunctions ({len(result['functions'])}):")
            for func in result['functions']:
                async_str = "async " if func['is_async'] else ""
                args_str = ', '.join(func['arguments'])
                print(f"  {async_str}def {func['name']}({args_str}) (line {func['line']})")
    else:
        print("Failed to extract AST from file", file=sys.stderr)
        sys.exit(1)