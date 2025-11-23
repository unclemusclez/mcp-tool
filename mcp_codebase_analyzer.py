import os
import subprocess
import asyncio
from pathlib import Path
from fastmcp import FastMCP
from fastmcp.utilities.types import Image
import mcp.types as types

# Create the FastMCP server instance using standard variable name
mcp = FastMCP("codebase-analyzer")

# Get the current workspace directory (parent of mcp-tool directory)
workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Define the path to the codebase_analyzer_workflow directory
workflow_dir = os.path.join(workspace_dir, 'codebase_analyzer_workflow')

# Debug: Print paths for troubleshooting
print(f"Debug: __file__ = {__file__}")
print(f"Debug: workspace_dir = {workspace_dir}")
print(f"Debug: workflow_dir = {workflow_dir}")
print(f"Debug: workflow_dir exists = {os.path.exists(workflow_dir)}")

# Create working directory if it doesn't exist
working_dir = '.redundancy-analysis'
if not Path(working_dir).exists():
    Path(working_dir).mkdir(parents=True, exist_ok=True)
    print(f"Created working directory: {working_dir}")

@mcp.tool
def extract_ast(file_path: str) -> str:
    """Extracts AST (Abstract Syntax Tree) from the provided code file"""
    try:
        # Convert to absolute path if not already
        if not os.path.isabs(file_path):
            file_path = os.path.join(workspace_dir, file_path)
        
        # Use the comprehensive AST extractor from codebase_analyzer_workflow
        ast_extractor_path = os.path.join(workflow_dir, 'ast_extractor.py')
        # Process single file - extract directory from file path
        target_dir = os.path.dirname(file_path) if os.path.isfile(file_path) else file_path
        
        # Run the comprehensive extractor
        result = subprocess.run(['/home/musclez/aie-hackathon/.venv/bin/python', ast_extractor_path, target_dir, '--format', 'json'], capture_output=True, text=True)
        if result.returncode != 0:
            return f"Error: {result.stderr}"
        
        # Parse the JSON output and create a concise summary for MCP interface
        try:
            import json
            data = json.loads(result.stdout)
            
            summary = f"AST Analysis for: {file_path}\n"
            summary += "=" * 50 + "\n\n"
            
            # If target is directory, analyze all files in it
            if os.path.isdir(target_dir):
                summary += f"Analyzing directory: {target_dir}\n"
                file_count = 0
                total_functions = 0
                total_classes = 0
                total_imports = 0
                
                for file_path_key, file_data in data.items():
                    if not file_path_key.endswith('.py'):
                        continue
                    file_count += 1
                    total_functions += len(file_data['functions'])
                    total_classes += len(file_data['classes'])
                    total_imports += len(file_data['modules']['imports'])
                
                summary += f"Found {file_count} Python file(s)\n"
                summary += f"Total imports: {total_imports}\n"
                summary += f"Total classes: {total_classes}\n"
                summary += f"Total functions: {total_functions}\n\n"
                
                # Show details for each file
                for file_path_key, file_data in data.items():
                    if not file_path_key.endswith('.py'):
                        continue
                    
                    short_name = os.path.basename(file_path_key)
                    imports_count = len(file_data['modules']['imports'])
                    functions_count = len(file_data['functions'])
                    classes_count = len(file_data['classes'])
                    
                    summary += f"File: {short_name}\n"
                    summary += f"  Imports: {imports_count}, Classes: {classes_count}, Functions: {functions_count}\n\n"
                    
            else:
                # Single file analysis
                for file_path_key, file_data in data.items():
                    if not file_path_key.endswith('.py'):
                        continue
                        
                    imports_count = len(file_data['modules']['imports'])
                    functions_count = len(file_data['functions'])
                    classes_count = len(file_data['classes'])
                    module_vars_count = len(file_data['modules']['variables'])
                    
                    summary += f"Imports ({imports_count}):\n"
                    for imp in file_data['modules']['imports'][:8]:
                        if imp['type'] == 'from_import':
                            name = imp.get('name', '')
                            alias = f" as {imp['alias']}" if imp.get('alias') else ""
                            summary += f"  from {imp['module']} import {name}{alias} (line {imp['line']})\n"
                        else:
                            alias = f" as {imp['alias']}" if imp.get('alias') else ""
                            summary += f"  import {imp['module']}{alias} (line {imp['line']})\n"
                    if imports_count > 8:
                        summary += f"  ... and {imports_count - 8} more imports\n"
                    
                    if classes_count > 0:
                        summary += f"\nClasses ({classes_count}):\n"
                        for cls in file_data['classes']:
                            summary += f"  class {cls['name']} (line {cls['line']})"
                            if cls['methods']:
                                methods_str = ', '.join([m['name'] for m in cls['methods'][:3]])
                                summary += f" - Methods: {methods_str}"
                                if len(cls['methods']) > 3:
                                    summary += f", +{len(cls['methods'])-3} more"
                            summary += "\n"
                    
                    summary += f"\nFunctions ({functions_count}):\n"
                    for func in file_data['functions']:
                        args_str = ', '.join([arg['name'] for arg in func['arguments'][:3]])
                        if len(func['arguments']) > 3:
                            args_str += ", ..."
                        summary += f"  def {func['name']}({args_str}) (line {func['line']})\n"
                    
                    break  # Only process the specific file
            
            return summary
            
        except json.JSONDecodeError:
            # Fallback to text format if JSON parsing fails
            result_text = subprocess.run(['/home/musclez/aie-hackathon/.venv/bin/python', ast_extractor_path, target_dir, '--format', 'text'], capture_output=True, text=True)
            if result_text.returncode != 0:
                return f"Error: {result_text.stderr}"
            return f"Output:\n{result_text.stdout}"
        except Exception as e:
            return f"Error processing AST output: {str(e)}"
    except Exception as e:
        return f"Error executing tool: {str(e)}"

@mcp.tool
def import_to_chromadb(file_path: str) -> str:
    """Imports code AST data into ChromaDB"""
    try:
        # First extract AST to JSON format
        ast_extractor_path = os.path.join(workflow_dir, 'ast_extractor.py')

        # Convert to absolute path if not already
        if not os.path.isabs(file_path):
            file_path = os.path.join(workspace_dir, file_path)

        # Determine target directory from file path
        target_dir = os.path.dirname(file_path) if os.path.isfile(file_path) else file_path

        # Extract AST to JSON
        ast_result = subprocess.run([
            '/home/musclez/aie-hackathon/.venv/bin/python',
            ast_extractor_path,
            target_dir,
            '--format', 'json'
        ], capture_output=True, text=True, cwd=workspace_dir)

        if ast_result.returncode != 0:
            return f"AST extraction failed: {ast_result.stderr}"

        # Now import the extracted JSON into ChromaDB
        chroma_importer_path = os.path.join(workflow_dir, 'chroma_ast_importer.py')

        # Use a unique collection name and sentence-transformers to avoid conflicts
        import_result = subprocess.run([
            '/home/musclez/aie-hackathon/.venv/bin/python',
            chroma_importer_path,
            target_dir,  # Pass the directory where JSON files were created
            '--collection', 'mcp_codebase',
            '--embedding', 'sentence-transformers'
        ], capture_output=True, text=True, cwd=workspace_dir)

        if import_result.returncode != 0:
            return f"ChromaDB import failed: {import_result.stderr}"

        return f"AST extraction successful:\n{ast_result.stdout}\n\nChromaDB import successful:\n{import_result.stdout}"

    except Exception as e:
        return f"Error executing tool: {str(e)}"

@mcp.tool
def search_similar_code(query: str) -> str:
    """Searches for code similar to the provided query"""
    try:
        similarity_search_path = os.path.join(workflow_dir, 'similarity_search.py')
        result = subprocess.run(['/home/musclez/aie-hackathon/.venv/bin/python', similarity_search_path, query], capture_output=True, text=True)
        if result.returncode != 0:
            return f"Error: {result.stderr}"
        return f"Output: {result.stdout}"
    except Exception as e:
        return f"Error executing tool: {str(e)}"

@mcp.tool
def generate_dependency_graph(file_path: str) -> str:
    """Generates a dependency graph of functions in the code"""
    try:
        dep_graph_path = os.path.join(workflow_dir, 'function_dependency_graph.py')
        # Always overwrite the dependency graph with a consistent filename
        output_path = os.path.join(workspace_dir, 'function_dependency_graph.png')
        result = subprocess.run([
            '/home/musclez/aie-hackathon/.venv/bin/python',
            dep_graph_path,
            file_path,
            '--output', output_path
        ], capture_output=True, text=True)
        if result.returncode != 0:
            return f"Error: {result.stderr}"
        return f"Output: {result.stdout}"
    except Exception as e:
        return f"Error executing tool: {str(e)}"

@mcp.tool
def view_dependency_graph() -> Image:
    """
    View the latest generated dependency graph visualization.
    This tool returns the dependency graph image for display in the web interface.
    """
    graph_path = os.path.join(workspace_dir, 'function_dependency_graph.png')

    if not os.path.exists(graph_path):
        return Image(data=b"No dependency graph found. Please generate one using the generate_dependency_graph tool first.", format="text")

    try:
        with open(graph_path, 'rb') as f:
            image_data = f.read()

        return Image(data=image_data, format="png")
    except Exception as e:
        return Image(data=f"Error reading graph: {str(e)}".encode(), format="text")

if __name__ == "__main__":
    # FastMCP automatically handles the server startup with stdio transport
    mcp.run()