import subprocess
from typing import Set
from .exceptions import DotnetCliError


def create_solution(solution_name: str, projects: Set[str]) -> None:
    """Create solution file and add all projects using dotnet CLI"""
    
    try:
        # Create new solution file (with force flag to overwrite if exists)
        subprocess.run(
            ['dotnet', 'new', 'sln', '-n', solution_name.replace('.sln', ''), '--force'],
            check=True,
            capture_output=True,
            text=True
        )
        
        # Add each project to the solution
        for project_path in projects:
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
        
    except subprocess.CalledProcessError as e:
        stderr_output = e.stderr if e.stderr else ""
        raise DotnetCliError(f"Failed to create solution {solution_name}: {stderr_output}")