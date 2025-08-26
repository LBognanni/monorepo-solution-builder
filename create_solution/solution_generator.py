import subprocess
from typing import Set, Dict
from collections import defaultdict
from .exceptions import DotnetCliError
from .path_utils import get_solution_folder


def create_solution(solution_name: str, projects: Set[str]) -> None:
    """Create solution file and add all projects using dotnet CLI with solution folders"""
    
    try:
        # Create new solution file (with force flag to overwrite if exists)
        subprocess.run(
            ['dotnet', 'new', 'sln', '-n', solution_name.replace('.sln', ''), '--force'],
            check=True,
            capture_output=True,
            text=True
        )
        
        # Group projects by solution folder
        projects_by_folder: Dict[str, Set[str]] = defaultdict(set)
        
        for project_path in projects:
            folder = get_solution_folder(project_path)
            if folder:
                projects_by_folder[folder].add(project_path)
            else:
                projects_by_folder[None].add(project_path)
        
        # Add projects without folders first
        if None in projects_by_folder:
            for project_path in projects_by_folder[None]:
                try:
                    subprocess.run(
                        ['dotnet', 'sln', solution_name, 'add', project_path],
                        check=True,
                        capture_output=True,
                        text=True
                    )
                except subprocess.CalledProcessError as e:
                    stderr_output = e.stderr if e.stderr else ""
                    raise DotnetCliError(
                        f"Failed to add project {project_path} to solution: {stderr_output}"
                    )
        
        # Add projects grouped by solution folder
        for folder_name, folder_projects in projects_by_folder.items():
            if folder_name is None:
                continue  # Already handled above
                
            for project_path in folder_projects:
                try:
                    subprocess.run(
                        ['dotnet', 'sln', solution_name, 'add', project_path, '--solution-folder', folder_name],
                        check=True,
                        capture_output=True,
                        text=True
                    )
                except subprocess.CalledProcessError as e:
                    stderr_output = e.stderr if e.stderr else ""
                    raise DotnetCliError(
                        f"Failed to add project {project_path} to solution folder {folder_name}: {stderr_output}"
                    )
        
    except subprocess.CalledProcessError as e:
        stderr_output = e.stderr if e.stderr else ""
        raise DotnetCliError(f"Failed to create solution {solution_name}: {stderr_output}")