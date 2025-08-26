class ProjectNotFoundError(Exception):
    """Raised when a referenced project file cannot be found"""
    pass


class InvalidProjectFileError(Exception):
    """Raised when project file contains invalid XML or structure"""
    pass


class DotnetCliError(Exception):
    """Raised when dotnet CLI commands fail"""
    pass