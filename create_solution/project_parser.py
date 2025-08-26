import xml.etree.ElementTree as ET
from typing import List
from .exceptions import InvalidProjectFileError


def parse_project_file(project_path: str) -> List[str]:
    """Parse .csproj file and return list of relative ProjectReference paths"""
    try:
        with open(project_path, 'r', encoding='utf-8') as file:
            content = file.read()
            
        if not content.strip():
            raise InvalidProjectFileError(f"Invalid XML in {project_path}: file is empty")
            
        root = ET.fromstring(content)
        
        project_references = []
        
        # Handle both namespaced and non-namespaced XML
        # Look for ProjectReference elements regardless of namespace
        for elem in root.iter():
            if elem.tag.endswith('ProjectReference'):
                include_attr = elem.get('Include')
                if include_attr:
                    project_references.append(include_attr)
        
        return project_references
        
    except ET.ParseError as e:
        raise InvalidProjectFileError(f"Invalid XML in {project_path}: {e}")
    except FileNotFoundError:
        raise