# Fast MCP Server for Codebase Analysis

A comprehensive Model Context Protocol (MCP) server that provides powerful code analysis tools including AST extraction, vector database integration, similarity search, and dependency graph generation.

## Overview

The Fast MCP Codebase Analyzer is a specialized server designed to provide intelligent code analysis capabilities through the MCP protocol. It offers four core tools that enable developers to analyze codebases, extract meaningful insights, and understand code structure and relationships.

**Key Features:**
- **AST Extraction**: Parse and analyze code structure using Abstract Syntax Trees
- **Vector Database Integration**: Store and index code representations using ChromaDB
- **Similarity Search**: Find similar code patterns and snippets
- **Dependency Graph Generation**: Visualize function and module dependencies
- **Multiple Language Support**: Works with Python codebases
- **Integration Ready**: Designed to work with MCP-compatible clients

## Prerequisites

- Python 3.8 or higher
- pip package manager
- Git (for cloning dependencies)

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd mcp-tool
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Linux/macOS:
source .venv/bin/activate
# On Windows:
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Verify Installation

```bash
python mcp_codebase_analyzer.py --help
```

## Configuration

### Environment Variables

Create a `.env` file in the project root if needed:

```bash
# Optional: Custom ChromaDB path
CHROMADB_PATH=./chroma_db

# Optional: Google API key for embeddings (if using cloud embeddings)
GOOGLE_API_KEY=your_api_key_here

# Optional: Custom model for embeddings
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

### Directory Structure

Ensure the following directory structure exists:

```
mcp-tool/
├── .venv/
├── .gitignore
├── .env (optional)
├── requirements.txt
├── mcp_codebase_analyzer.py
├── README.md
└── ../codebase_analyzer_workflow/
    ├── ast_extractor.py
    ├── chroma_ast_importer.py
    ├── similarity_search.py
    ├── function_dependency_graph.py
    └── ...
```

## Tools Description

### 1. extract_ast

Extracts Abstract Syntax Tree (AST) information from Python code files. This tool parses the source code and provides structured representation of the code's syntax and semantics.

**Purpose:**
- Code structure analysis
- Syntax validation
- Automated refactoring preparation
- Code quality assessment

**Parameters:**
- `file_path` (required): Path to the Python source file

### 2. import_to_chromadb

Imports AST data into ChromaDB vector database for storage and indexing. This enables semantic search and similarity analysis of code patterns.

**Purpose:**
- Persistent storage of code analysis results
- Semantic code search preparation
- Code pattern indexing
- Knowledge base creation

**Parameters:**
- `file_path` (required): Path to the Python source file to import

### 3. search_similar_code

Searches for code similar to the provided query using vector similarity. This leverages the stored embeddings in ChromaDB to find conceptually similar code.

**Purpose:**
- Code reuse discovery
- Pattern identification
- Duplicate code detection
- Code modernization assistance

**Parameters:**
- `query` (required): Natural language description or code snippet to search for

### 4. generate_dependency_graph

Generates a dependency graph showing function calls and module relationships within the codebase. This helps understand code architecture and identify potential coupling issues.

**Purpose:**
- Architecture visualization
- Impact analysis
- Refactoring planning
- Technical debt assessment

**Parameters:**
- `file_path` (required): Path to the Python source file for analysis

## Example Usage

### Using with MCP Client

Connect to the server using any MCP-compatible client:

```python
# Example: Connecting to the MCP server
import asyncio
from mcp import ClientSession

async def main():
    async with ClientSession("mcp_codebase_analyzer.py") as session:
        # Initialize connection
        await session.initialize()
        
        # List available tools
        tools = await session.list_tools()
        print("Available tools:", tools)
```

### Example 1: Extract AST from a Python File

```python
# Extract AST from main.py
result = await session.call_tool(
    "extract_ast",
    arguments={
        "file_path": "./src/main.py"
    }
)
print(result.content[0].text)
```

### Example 2: Import Code to Vector Database

```python
# Import a module to ChromaDB for search
result = await session.call_tool(
    "import_to_chromadb",
    arguments={
        "file_path": "./src/utils.py"
    }
)
print(result.content[0].text)
```

### Example 3: Search for Similar Code

```python
# Search for similar authentication code
result = await session.call_tool(
    "search_similar_code",
    arguments={
        "query": "user authentication with JWT tokens"
    }
)
print(result.content[0].text)
```

### Example 4: Generate Dependency Graph

```python
# Generate dependency graph for a module
result = await session.call_tool(
    "generate_dependency_graph",
    arguments={
        "file_path": "./src/controllers.py"
    }
)
print(result.content[0].text)
```

## Troubleshooting

### Common Issues

#### 1. Import Errors
**Problem**: Module import failures
**Solution**: 
```bash
# Ensure virtual environment is activated
source .venv/bin/activate  # Linux/macOS
.venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

#### 2. ChromaDB Connection Issues
**Problem**: Cannot connect to vector database
**Solution**:
```bash
# Check if ChromaDB path exists
ls -la ./chroma_db/

# Recreate database if corrupted
rm -rf ./chroma_db/
# Re-import your code files
```

#### 3. Python File Parsing Errors
**Problem**: AST extraction fails on certain files
**Solution**:
- Ensure the file path is correct and accessible
- Check that the Python file has valid syntax
- Verify file permissions
- Use absolute paths if relative paths cause issues

#### 4. Memory Issues with Large Codebases
**Problem**: Server runs out of memory during analysis
**Solution**:
```bash
# Process files individually rather than whole directories
# Increase system memory or process files in smaller batches
# Use file filtering to exclude test files or generated code
```

#### 5. Missing Dependencies
**Problem**: Tools fail due to missing packages
**Solution**:
```bash
# Update requirements
pip install --upgrade -r requirements.txt

# Install specific missing packages
pip install fastmcp chromadb google-genai sentence-transformers
```

### Performance Tips

1. **Batch Processing**: Process multiple files sequentially rather than in parallel
2. **File Filtering**: Exclude non-code files (tests, docs, generated code)
3. **Memory Management**: Clear vector database periodically for large codebases
4. **Caching**: Enable ChromaDB persistence to avoid re-indexing

### Debug Mode

Enable debug logging by setting environment variables:

```bash
export MCP_DEBUG=1
export LOG_LEVEL=DEBUG
python mcp_codebase_analyzer.py
```

### Getting Help

For additional support:
1. Check the logs for detailed error messages
2. Verify all dependencies are correctly installed
3. Test with simple Python files first
4. Ensure the codebase_analyzer_workflow directory exists and contains required scripts

## Architecture

The MCP server acts as a wrapper around the `codebase_analyzer_workflow` tools, providing a standardized interface for:

```
MCP Client
    ↓
mcp_codebase_analyzer.py (MCP Server)
    ↓
codebase_analyzer_workflow/
    ├── ast_extractor.py
    ├── chroma_ast_importer.py  
    ├── similarity_search.py
    └── function_dependency_graph.py
```

## Version Information

- **Server Version**: 1.0.0
- **Protocol**: Model Context Protocol (MCP)
- **Python Compatibility**: 3.8+
- **License**: [Your License Here]

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

[Specify your license here]