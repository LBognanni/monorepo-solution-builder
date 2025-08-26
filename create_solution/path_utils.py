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