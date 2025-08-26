import argparse
import sys
import os
from .dependency_resolver import resolve_all_dependencies
from .solution_generator import create_solution
from .exceptions import ProjectNotFoundError, DotnetCliError


def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="Create .NET solution files by automatically discovering and including all project dependencies"
    )
    
    parser.add_argument(
        '-o', '--output',
        required=True,
        help='Output solution file name (must have .sln extension)'
    )
    
    parser.add_argument(
        'projects',
        nargs='+',
        help='List of .csproj files to include in the solution'
    )
    
    return parser.parse_args()


def validate_arguments(args):
    """Validate parsed arguments"""
    # Validate output file extension
    if not args.output.endswith('.sln'):
        raise ValueError("Output file must have .sln extension")
    
    # Validate at least one project provided
    if not args.projects:
        raise ValueError("Must provide at least one project file")
    
    # Validate all project files exist and have correct extension
    for project in args.projects:
        if not project.endswith('.csproj'):
            raise ValueError(f"Project file {project} must have .csproj extension")
        
        if not os.path.exists(project):
            raise FileNotFoundError(f"Project file not found: {project}")


def main():
    """Main entry point"""
    try:
        # Parse and validate arguments
        args = parse_arguments()
        validate_arguments(args)
        
        # Resolve all dependencies
        all_projects = resolve_all_dependencies(args.projects)
        
        # Create solution
        create_solution(args.output, all_projects)
        
        # Success message
        print(f"Solution '{args.output}' created successfully with {len(all_projects)} projects.")
        return 0
        
    except ValueError as e:
        print(f"Error: {e}")
        return 1
    
    except ProjectNotFoundError as e:
        print(f"Error: {e}")
        return 2
    
    except DotnetCliError as e:
        print(f"Error: {e}")
        return 3
    
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 4


if __name__ == '__main__':
    sys.exit(main())