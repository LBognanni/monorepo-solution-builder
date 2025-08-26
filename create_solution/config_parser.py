import json
import os
from typing import List, Dict, Any
from pathlib import Path
from .exceptions import InvalidProjectFileError


class SolutionConfig:
    """Configuration for a single solution"""
    
    def __init__(self, name: str, projects: List[str]):
        self.name = name
        self.projects = projects
    
    def __repr__(self):
        return f"SolutionConfig(name='{self.name}', projects={len(self.projects)})"


class ConfigFile:
    """Configuration file parser and validator"""
    
    def __init__(self, version: str, solutions: List[SolutionConfig]):
        self.version = version
        self.solutions = solutions
    
    @classmethod
    def load_from_file(cls, config_path: str) -> 'ConfigFile':
        """Load and parse configuration from JSON file"""
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            raise InvalidProjectFileError(f"Invalid JSON in configuration file {config_path}: {e}")
        
        return cls._parse_config(data, config_path)
    
    @classmethod
    def _parse_config(cls, data: Dict[str, Any], config_path: str) -> 'ConfigFile':
        """Parse and validate configuration data"""
        # Validate required fields
        if 'version' not in data:
            raise InvalidProjectFileError("Configuration file must contain 'version' field")
        
        if 'solutions' not in data:
            raise InvalidProjectFileError("Configuration file must contain 'solutions' field")
        
        version = data['version']
        if not isinstance(version, str):
            raise InvalidProjectFileError("Configuration 'version' must be a string")
        
        solutions_data = data['solutions']
        if not isinstance(solutions_data, list):
            raise InvalidProjectFileError("Configuration 'solutions' must be an array")
        
        if len(solutions_data) == 0:
            raise InvalidProjectFileError("Configuration 'solutions' array cannot be empty")
        
        # Parse solutions
        solutions = []
        config_dir = Path(config_path).parent
        
        for i, solution_data in enumerate(solutions_data):
            if not isinstance(solution_data, dict):
                raise InvalidProjectFileError(f"Solution {i} must be an object")
            
            if 'name' not in solution_data:
                raise InvalidProjectFileError(f"Solution {i} must contain 'name' field")
            
            if 'projects' not in solution_data:
                raise InvalidProjectFileError(f"Solution {i} must contain 'projects' field")
            
            name = solution_data['name']
            if not isinstance(name, str):
                raise InvalidProjectFileError(f"Solution {i} 'name' must be a string")
            
            if not name.endswith('.sln'):
                raise InvalidProjectFileError(f"Solution {i} name '{name}' must end with '.sln'")
            
            projects_data = solution_data['projects']
            if not isinstance(projects_data, list):
                raise InvalidProjectFileError(f"Solution {i} 'projects' must be an array")
            
            if len(projects_data) == 0:
                raise InvalidProjectFileError(f"Solution {i} 'projects' array cannot be empty")
            
            # Resolve project paths relative to config file
            resolved_projects = []
            for j, project_path in enumerate(projects_data):
                if not isinstance(project_path, str):
                    raise InvalidProjectFileError(f"Solution {i} project {j} must be a string")
                
                if not project_path.endswith('.csproj'):
                    raise InvalidProjectFileError(f"Solution {i} project {j} '{project_path}' must end with '.csproj'")
                
                # Resolve relative paths relative to config file directory
                if not os.path.isabs(project_path):
                    resolved_path = str((config_dir / project_path).resolve())
                else:
                    resolved_path = project_path
                
                resolved_projects.append(resolved_path)
            
            solutions.append(SolutionConfig(name, resolved_projects))
        
        return cls(version, solutions)
    
    def __repr__(self):
        return f"ConfigFile(version='{self.version}', solutions={len(self.solutions)})"