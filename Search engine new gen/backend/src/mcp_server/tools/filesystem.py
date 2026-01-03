
import os
import re
import fnmatch
import sys
from typing import List, Dict, Any

def grep_search(pattern: str, path: str = ".", includes: List[str] = None) -> List[Dict[str, Any]]:
    """
    Searches for a regex pattern in files within a directory.
    
    Args:
        pattern: Regex pattern to search for.
        path: Root directory to search (default: current directory).
        includes: List of file patterns to include (e.g. ["*.py", "*.md"]).
    
    Returns:
        List of matches with file path, line number, and content.
    """
    matches = []
    
    # Compile regex for performance
    try:
        regex = re.compile(pattern, re.IGNORECASE)
    except re.error:
        return [{"error": f"Invalid regex pattern: {pattern}"}]

    # Walk the directory tree
    for root, dirs, files in os.walk(path):
        # Exclude common ignore dirs
        dirs[:] = [d for d in dirs if d not in {'.git', '__pycache__', 'node_modules', '.venv', 'dist', 'build'}]
        
        for file in files:
            # Filter by includes if provided
            if includes:
                if not any(fnmatch.fnmatch(file, inc) for inc in includes):
                    continue
            
            file_path = os.path.join(root, file)
            
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    for line_num, line in enumerate(f, 1):
                        if regex.search(line):
                            matches.append({
                                "file": file_path,
                                "line": line_num,
                                "content": line.strip(),
                                # relative path for cleaner UI
                                "display_path": os.path.relpath(file_path, path)
                            })
                            # Limit matches per file to avoid huge payloads? 
                            # For now let's grab all or cap total matches
                            if len(matches) > 100:
                                return matches
            except Exception:
                # Skip unreadable files
                continue
                
    return matches

def open_file(path: str) -> Dict[str, Any]:
    """
    Opens a file using the default system application.
    
    Args:
        path: Absolute path to the file.
    """
    try:
        if not os.path.exists(path):
            return {"error": f"File not found: {path}"}
            
        if os.name == 'nt': # Windows
            os.startfile(path)
        else: # MacOS/Linux
            import subprocess
            opener = 'open' if sys.platform == 'darwin' else 'xdg-open'
            subprocess.call([opener, path])
            
        return {"status": "success", "message": f"Opened {path}"}
    except Exception as e:
        return {"error": str(e)}
