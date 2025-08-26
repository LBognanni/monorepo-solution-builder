from typing import List, Set
from collections import deque
from .path_utils import resolve_project_reference, validate_project_exists, get_project_filename
from .project_parser import parse_project_file
from .exceptions import ProjectNotFoundError


def resolve_all_dependencies(initial_projects: List[str]) -> Set[str]:
    """Recursively resolve all dependencies and return unique set of project paths"""
    
    # Track all discovered projects by absolute path
    all_projects = set()
    
    # Track projects by filename for deduplication
    seen_filenames = {}
    
    # Track queued projects to avoid duplicate queue entries
    queued_projects = set(initial_projects)
    
    # Queue for breadth-first traversal
    project_queue = deque(initial_projects)
    
    while project_queue:
        current_project = project_queue.popleft()
        
        # Skip if we've already processed this exact path
        if current_project in all_projects:
            continue
        
        # Check for filename duplication first (faster than file I/O)
        filename = get_project_filename(current_project)
        if filename in seen_filenames:
            # Skip this project as we already have one with the same filename
            continue
            
        # Validate project exists (only after deduplication check)
        if not validate_project_exists(current_project):
            raise ProjectNotFoundError(f"Project file not found: {current_project}")
        
        # Add to our tracking sets
        all_projects.add(current_project)
        seen_filenames[filename] = current_project
        
        # Parse dependencies
        try:
            project_references = parse_project_file(current_project)
        except Exception as e:
            # Re-raise parsing errors
            raise
        
        # Resolve and queue dependencies
        for relative_ref in project_references:
            absolute_ref = resolve_project_reference(current_project, relative_ref)
            
            # Only queue if not already processed or queued (avoid cycles and duplicates)
            if absolute_ref not in all_projects and absolute_ref not in queued_projects:
                project_queue.append(absolute_ref)
                queued_projects.add(absolute_ref)
    
    return all_projects