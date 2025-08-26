import os
from pathlib import Path


def resolve_project_reference(base_project_path: str, relative_ref: str) -> str:
    """Resolve relative project reference to absolute path"""
    base_dir = Path(base_project_path).parent
    resolved_path = (base_dir / relative_ref).resolve()
    return str(resolved_path)


def validate_project_exists(path: str) -> bool:
    """Check if project file exists"""
    return os.path.exists(path) and os.path.isfile(path)


def get_project_filename(path: str) -> str:
    """Extract filename for deduplication logic"""
    return Path(path).name


def get_solution_folder(project_path: str) -> str:
    """
    Extract solution folder name from project path.
    
    Returns the first directory name after 'src' if it exists and there's 
    at least one more directory level before the project file.
    
    Examples:
    - src/ProjectA/ProjectA.csproj -> None
    - src/Web/ProjectB/ProjectB.csproj -> "Web"  
    - src/Assets/test/ProjectC/ProjectC.csproj -> "Assets"
    """
    path = Path(project_path)
    parts = [p.lower() for p in path.parts]
    
    # Find the last occurrence of 'src' in the path (case insensitive)
    src_indices = [i for i, part in enumerate(parts) if part == 'src']
    
    if not src_indices:
        return None
    
    src_index = src_indices[-1]  # Use the last 'src' directory
    
    # Get the original cased parts for return value
    original_parts = path.parts
    
    # Check if there's at least one directory after src and before the project file
    # Path structure should be: .../src/folder/project_dir/project.csproj
    remaining_parts = original_parts[src_index + 1:]
    
    if len(remaining_parts) < 3:  # Need at least folder + project_dir + project_file
        return None
    
    # For src/ProjectA/ProjectA.csproj -> remaining_parts = ['ProjectA', 'ProjectA.csproj'] -> len=2, return None
    # For src/Web/ProjectB/ProjectB.csproj -> remaining_parts = ['Web', 'ProjectB', 'ProjectB.csproj'] -> len=3, return 'Web'
    
    # Return the first directory after src (the folder name)
    return remaining_parts[0]