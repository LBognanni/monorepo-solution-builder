import argparse
import sys
import os
from .dependency_resolver import resolve_all_dependencies
from .solution_generator import create_solution
from .config_parser import ConfigFile
from .exceptions import ProjectNotFoundError, DotnetCliError, InvalidProjectFileError


def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="Create .NET solution files by automatically discovering and including all project dependencies"
    )
    
    # Create mutually exclusive group for single solution vs config file
    mode_group = parser.add_mutually_exclusive_group(required=True)
    
    mode_group.add_argument(
        '-c', '--config',
        help='JSON configuration file for batch solution generation'
    )
    
    mode_group.add_argument(
        '-o', '--output', 
        help='Output solution file name (must have .sln extension)'
    )
    
    parser.add_argument(
        'projects',
        nargs='*',  # Changed from '+' to '*' to allow empty when using config
        help='List of .csproj files to include in the solution (required with -o/--output)'
    )
    
    return parser.parse_args()


def validate_arguments(args):
    """Validate parsed arguments"""
    if args.config:
        # Config mode - validate config file exists
        if not os.path.exists(args.config):
            raise FileNotFoundError(f"Configuration file not found: {args.config}")
        
        if args.projects:
            raise ValueError("Cannot specify project files when using configuration file mode")
    
    elif args.output:
        # Single solution mode - validate output and projects
        if not args.output.endswith('.sln'):
            raise ValueError("Output file must have .sln extension")
        
        if not args.projects:
            raise ValueError("Must provide at least one project file when using -o/--output")
        
        # Validate all project files exist and have correct extension
        for project in args.projects:
            if not project.endswith('.csproj'):
                raise ValueError(f"Project file {project} must have .csproj extension")
            
            if not os.path.exists(project):
                raise FileNotFoundError(f"Project file not found: {project}")
    
    else:
        raise ValueError("Must specify either -c/--config or -o/--output")


def main():
    """Main entry point"""
    try:
        # Parse and validate arguments
        args = parse_arguments()
        validate_arguments(args)
        
        if args.config:
            # Configuration file mode - generate multiple solutions
            return handle_config_mode(args.config)
        else:
            # Single solution mode - generate one solution
            return handle_single_mode(args.output, args.projects)
        
    except (ValueError, InvalidProjectFileError) as e:
        print(f"Error: {e}")
        return 1
    
    except (FileNotFoundError, ProjectNotFoundError) as e:
        print(f"Error: {e}")
        return 2
    
    except DotnetCliError as e:
        print(f"Error: {e}")
        return 3
    
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 4


def handle_single_mode(output_file: str, projects: list) -> int:
    """Handle single solution generation mode"""
    # Resolve all dependencies
    all_projects = resolve_all_dependencies(projects)
    
    # Create solution
    create_solution(output_file, all_projects)
    
    # Success message
    print(f"Solution '{output_file}' created successfully with {len(all_projects)} projects.")
    return 0


def handle_config_mode(config_path: str) -> int:
    """Handle configuration file mode - generate multiple solutions"""
    # Load and parse configuration
    config = ConfigFile.load_from_file(config_path)
    
    print(f"Loaded configuration version {config.version} with {len(config.solutions)} solutions")
    
    total_solutions = 0
    total_projects = 0
    
    for solution_config in config.solutions:
        print(f"Generating solution: {solution_config.name}")
        
        try:
            # Resolve all dependencies for this solution
            all_projects = resolve_all_dependencies(solution_config.projects)
            
            # Create solution
            create_solution(solution_config.name, all_projects)
            
            total_solutions += 1
            total_projects += len(all_projects)
            
            print(f"  [OK] '{solution_config.name}' created with {len(all_projects)} projects")
            
        except Exception as e:
            print(f"  [FAILED] Failed to create '{solution_config.name}': {e}")
            return 3  # Exit on first failure
    
    # Success summary
    print(f"\nBatch generation completed: {total_solutions} solutions created with {total_projects} total projects.")
    return 0


if __name__ == '__main__':
    sys.exit(main())