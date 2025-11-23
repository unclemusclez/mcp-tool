#!/usr/bin/env python3
"""
FastMCP tool to view dependency graph images
"""

import io
import os
from fastmcp import FastMCP
from fastmcp.utilities.types import Image

# Create server
mcp = FastMCP("dependency-graph-viewer")

def find_dependency_graph():
    """Find the most recent dependency graph PNG file."""
    search_paths = [
        "/home/musclez/aie-hackathon/function_dependency_graph.png",
        "./function_dependency_graph.png",
        "function_dependency_graph.png"
    ]
    
    for path in search_paths:
        if os.path.exists(path):
            return path
    return None

@mcp.tool
def view_dependency_graph() -> Image:
    """
    View the latest generated dependency graph visualization.
    This tool returns the dependency graph image for display in the web interface.
    """
    graph_path = find_dependency_graph()
    
    if not graph_path:
        return Image(data=b"No dependency graph found. Please generate one using the generate_dependency_graph tool first.", format="text")
    
    try:
        with open(graph_path, 'rb') as f:
            image_data = f.read()
        
        return Image(data=image_data, format="png")
    except Exception as e:
        return Image(data=f"Error reading graph: {str(e)}".encode(), format="text")

if __name__ == "__main__":
    mcp.run()