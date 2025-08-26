# C# Solution Generator

## Overview
A Python command-line tool that creates .NET solution files by automatically discovering and including all project dependencies from a given set of .csproj files. Supports both single solution generation and batch processing using configuration files.

## Why Use This Tool?

### Monorepo Team Productivity
In large monorepos with dozens or hundreds of C# projects, teams often struggle with:

**🔧 Problem: Manual Solution Maintenance**
- Developers spend hours manually creating and maintaining solution files
- Adding new project dependencies requires updating multiple solution files
- Forgetting to include transitive dependencies leads to build failures
- Solution files become outdated as project references change

**✅ Solution: Automated Dependency Discovery**
- Automatically discovers and includes all transitive dependencies
- One command generates complete, up-to-date solution files
- No more manual dependency hunting or forgotten references

**🔧 Problem: Team-Specific Solutions**  
- Different teams need different subsets of the monorepo
- Frontend teams don't want backend projects cluttering their IDE
- API teams need focused solutions without UI components
- Shared libraries should be included automatically across solutions

**✅ Solution: Targeted Solution Generation**
- Generate lean, team-focused solutions with only relevant projects
- Configuration files define multiple solution strategies
- Shared dependencies automatically included without manual specification

**🔧 Problem: IDE Performance Issues**
- Loading entire monorepo solutions causes slow IDE startup
- IntelliSense becomes sluggish with too many irrelevant projects
- Build times increase when unnecessary projects are included
- Memory usage spikes with large solution files

**✅ Solution: Optimized Solution Scope**
- Create smaller, focused solutions for faster IDE performance
- Teams work with only the projects they need
- Reduced build times and memory consumption
- Improved developer experience and productivity

### Real-World Scenarios

**Scenario 1: Frontend Team**
```bash
python create_solution.py -o frontend.sln src/Web/MyApp.Web/MyApp.Web.csproj
# Result: Clean solution with web project + all required backend dependencies
```

**Scenario 2: Multiple Team Solutions**
```json
{
  "version": "1.0.0", 
  "solutions": [
    {
      "name": "frontend-team.sln",
      "projects": ["src/Web/MyApp.Web/MyApp.Web.csproj"]
    },
    {
      "name": "api-team.sln", 
      "projects": ["src/API/MyApp.API/MyApp.API.csproj"]
    },
    {
      "name": "full-stack.sln",
      "projects": [
        "src/Web/MyApp.Web/MyApp.Web.csproj",
        "src/API/MyApp.API/MyApp.API.csproj"
      ]
    }
  ]
}
```

**Scenario 3: CI/CD Pipeline Integration**
- Automatically generate solutions as part of build process
- Ensure all dependencies are always included in deployment builds
- Generate test-specific solutions for faster CI execution

## Features

### Core Functionality
- **Recursive Dependency Discovery**: Automatically resolves all `<ProjectReference>` dependencies
- **Solution Folders**: Organizes projects into solution folders based on directory structure
- **Cross-Platform**: Works on Windows, macOS, and Linux
- **Deduplication**: Projects with same filename are treated as identical
- **Error Handling**: Comprehensive error reporting with appropriate exit codes
- **Path Resolution**: Handles relative paths in `<ProjectReference>` elements

### Solution Folder Organization
Projects are automatically organized into solution folders based on their directory structure:
- `src/ProjectA/ProjectA.csproj` → Root level (no folder)
- `src/Web/ProjectB/ProjectB.csproj` → **Web** folder
- `src/Assets/ProjectC/ProjectC.csproj` → **Assets** folder
- `src/Common/Utils/ProjectD/ProjectD.csproj` → **Common** folder

## Usage

### Single Solution Mode
Generate a single solution file from specific projects:
```bash
python create_solution.py -o MySolution.sln project1.csproj project2.csproj [...]
python create_solution.py --output MySolution.sln project1.csproj project2.csproj [...]
```

### Batch Configuration Mode
Generate multiple solutions from a JSON configuration file:
```bash
python create_solution.py -c config.json
python create_solution.py --config solutions-config.json
```

### Configuration File Format
Create a JSON configuration file to generate multiple solutions at once:

```json
{
    "version": "1.0.0",
    "solutions": [
        {
            "name": "web-server.sln",
            "projects": [
                "src/web-server/web-server.csproj",
                "src/common/common.csproj"
            ]
        },
        {
            "name": "data-processor.sln", 
            "projects": [
                "src/data-processor/data-processor.csproj",
                "src/common/common.csproj"
            ]
        },
        {
            "name": "everything.sln",
            "projects": [
                "src/web-server/web-server.csproj",
                "src/data-processor/data-processor.csproj",
                "src/common/common.csproj"
            ]
        }
    ]
}
```

#### Configuration Schema
- **`version`** (string): Configuration file version (e.g., "1.0.0")
- **`solutions`** (array): Array of solution configurations
  - **`name`** (string): Solution file name (must end with `.sln`)
  - **`projects`** (array): Array of project file paths (relative to config file)

### Examples

#### Generate Single Solution
```bash
python create_solution.py -o MyApp.sln src/MyApp.Web/MyApp.Web.csproj
```
This will:
1. Parse `MyApp.Web.csproj` and discover all its dependencies
2. Create `MyApp.sln` with all discovered projects organized in solution folders
3. Output: `Solution 'MyApp.sln' created successfully with X projects.`

#### Generate Multiple Solutions
```bash
python create_solution.py -c project-config.json
```
This will:
1. Load configuration from `project-config.json`
2. Generate each solution defined in the configuration
3. Output progress for each solution created

## Program Architecture

### Module Structure

#### 1. Main CLI Module (`main.py`)
**Purpose**: Entry point, argument parsing, orchestration, error handling
- Parse command line arguments using `argparse`
- Validate output filename has `.sln` extension
- Validate all input `.csproj` files exist
- Orchestrate the dependency resolution and solution creation process
- Handle errors and provide appropriate exit codes
- Minimal business logic - delegates to other modules

#### 2. Project Parser Module (`project_parser.py`)
**Purpose**: Parse .csproj XML files and extract project references
```python
def parse_project_file(project_path: str) -> List[str]:
    """Parse .csproj file and return list of relative ProjectReference paths"""
```
- Use `xml.etree.ElementTree` (built-in XML parser)
- Extract `<ProjectReference Include="..." />` elements
- Return list of relative paths from the project references
- Handle XML parsing errors gracefully

#### 3. Dependency Resolver Module (`dependency_resolver.py`)
**Purpose**: Recursively discover all project dependencies with deduplication
```python
def resolve_all_dependencies(initial_projects: List[str]) -> Set[str]:
    """Recursively resolve all dependencies and return unique set of project paths"""
```
- Perform breadth-first or depth-first traversal of dependency graph
- Convert relative paths to absolute paths for each project reference
- Deduplicate projects based on filename only
- Validate that all referenced project files exist
- Handle circular dependencies gracefully (avoid infinite loops)
- Return complete set of unique project paths

#### 4. Solution Generator Module (`solution_generator.py`)
**Purpose**: Interface with dotnet CLI to create solution files
```python
def create_solution(solution_name: str, projects: Set[str]) -> None:
    """Create solution file and add all projects using dotnet CLI"""
```
- Execute `dotnet sln new {solution_name}` to create solution file
- Execute `dotnet sln {solution_name} add {project_path}` for each project
- Handle subprocess calls and check for errors
- Provide meaningful error messages for CLI failures

#### 5. Path Utils Module (`path_utils.py`)
**Purpose**: Path manipulation and validation utilities
```python
def resolve_project_reference(base_project_path: str, relative_ref: str) -> str:
    """Resolve relative project reference to absolute path"""

def validate_project_exists(path: str) -> bool:
    """Check if project file exists"""

def get_project_filename(path: str) -> str:
    """Extract filename for deduplication logic"""
```
- Handle relative path resolution (`../`, `./`)
- Cross-platform path handling (Windows/Unix)
- File existence validation
- Filename extraction for deduplication

### Data Flow
1. **Input Validation**: Validate command line arguments and input file existence
2. **Dependency Resolution**: Parse initial projects and recursively discover all dependencies
3. **Deduplication**: Remove duplicate projects based on filename
4. **Solution Creation**: Use dotnet CLI to create solution and add all projects

### Key Data Structures
- **Project Tracking**: `Set[str]` of absolute paths to prevent duplicates
- **Dependency Graph**: `Dict[str, List[str]]` mapping project paths to their dependencies
- **Work Queue**: For traversal of dependency graph

## Error Handling Strategy

### Custom Exception Classes
```python
class ProjectNotFoundError(Exception):
    """Raised when a referenced project file cannot be found"""

class InvalidProjectFileError(Exception):
    """Raised when project file contains invalid XML or structure"""

class DotnetCliError(Exception):
    """Raised when dotnet CLI commands fail"""
```

### Error Handling Approach
- **Early Validation**: Check all inputs before starting dependency resolution
- **Fail Fast**: Exit immediately when any referenced project cannot be found
- **Clear Error Messages**: Indicate which specific project reference failed
- **Appropriate Exit Codes**: Non-zero exit codes for different failure modes

## Testing Strategy

### Unit Testing Only
Focus on testing Python logic without external dependencies (no actual .csproj files or dotnet CLI calls).

### Test Modules

#### 1. Project Parser Tests (`test_project_parser.py`)
```python
def test_parse_project_with_references():
    # Test parsing valid .csproj with multiple <ProjectReference> elements

def test_parse_project_no_references():
    # Test .csproj file with no project references

def test_parse_project_malformed_xml():
    # Test error handling for invalid XML

def test_parse_project_different_namespaces():
    # Test different XML namespace variations

def test_parse_project_file_not_found():
    # Test file doesn't exist error handling
```

#### 2. Dependency Resolver Tests (`test_dependency_resolver.py`)
```python
def test_single_level_dependency():
    # A references B - should return {A, B}

def test_transitive_dependencies():
    # A → B → C should return {A, B, C}

def test_diamond_dependencies():
    # A → {B,C}, B → D, C → D should return {A, B, C, D} (D only once)

def test_circular_dependency_handling():
    # A → B → A should handle gracefully without infinite loop

def test_duplicate_detection_by_filename():
    # ProjectA.csproj in different dirs should be treated as same project

def test_missing_referenced_project():
    # Should raise error when referenced project doesn't exist

def test_relative_path_resolution():
    # Test resolving ../OtherProject/Project.csproj correctly
```

#### 3. Path Utils Tests (`test_path_utils.py`)
```python
def test_resolve_relative_reference():
    # Test ../Project/Project.csproj resolution

def test_resolve_current_dir_reference():
    # Test ./Project.csproj resolution

def test_get_project_filename():
    # Extract filename for deduplication

def test_validate_project_exists():
    # File existence checking

def test_cross_platform_paths():
    # Ensure paths work on Windows and Unix
```

#### 4. Solution Generator Tests (`test_solution_generator.py`)
```python
@mock.patch('subprocess.run')
def test_create_solution_success(mock_run):
    # Mock successful dotnet sln commands

@mock.patch('subprocess.run')
def test_create_solution_dotnet_error(mock_run):
    # Mock dotnet CLI failure

@mock.patch('subprocess.run')
def test_solution_commands_sequence(mock_run):
    # Verify exact sequence: dotnet sln new, then multiple dotnet sln add
```

#### 5. Main CLI Tests (`test_main.py`)
```python
def test_argument_parsing():
    # Test argparse with various input combinations

def test_invalid_arguments():
    # Missing output file, no projects, etc.

def test_output_validation():
    # Ensure .sln extension handling

@mock.patch('dependency_resolver.resolve_all_dependencies')
@mock.patch('solution_generator.create_solution')
def test_main_orchestration(mock_create, mock_resolve):
    # Test main flow without actual file operations
```

### Test Fixtures and Utilities

#### Mock .csproj Content
```python
SIMPLE_CSPROJ = """<?xml version="1.0" encoding="utf-8"?>
<Project Sdk="Microsoft.NET.Sdk">
  <ItemGroup>
    <ProjectReference Include="../ProjectB/ProjectB.csproj" />
  </ItemGroup>
</Project>"""

NO_REFS_CSPROJ = """<?xml version="1.0" encoding="utf-8"?>
<Project Sdk="Microsoft.NET.Sdk">
</Project>"""
```

#### Test Helpers
```python
def create_temp_csproj(tmpdir, name, content):
    # Helper to create temporary .csproj files for testing

def mock_file_system(projects_dict):
    # Mock file system with dict of {path: content}
```

### Mocking Strategy
- **File operations**: Use `pytest`'s `tmpdir` fixture and `mock_open`
- **Subprocess calls**: Mock `subprocess.run` for dotnet CLI
- **File existence**: Mock `os.path.exists` and `os.path.isfile`
- **Path operations**: Test with real path operations but use temp directories

### Test Organization
```
tests/
├── __init__.py
├── test_project_parser.py
├── test_dependency_resolver.py
├── test_path_utils.py
├── test_solution_generator.py
├── test_main.py
└── conftest.py  # pytest fixtures and test data
```

## Implementation Details

### Dependencies
- **Python Standard Library**: `argparse`, `xml.etree.ElementTree`, `subprocess`, `os`, `pathlib`
- **Testing**: `pytest`, `unittest.mock`

### Project Structure
```
create_solution/
├── __init__.py
├── main.py
├── project_parser.py
├── dependency_resolver.py
├── solution_generator.py
├── path_utils.py
└── exceptions.py

tests/
├── __init__.py
├── test_project_parser.py
├── test_dependency_resolver.py
├── test_path_utils.py
├── test_solution_generator.py
├── test_main.py
└── conftest.py

setup.py
requirements.txt
README.md
```

### Configuration Files
- **setup.py**: Package configuration for installable CLI tool
- **requirements.txt**: Dependencies (minimal, mostly testing dependencies)
- **README.md**: Usage instructions and examples

## Development Phases

### Phase 1: Core Infrastructure
1. Set up project structure and testing framework
2. Implement path utilities module
3. Implement project parser module
4. Write corresponding unit tests

### Phase 2: Dependency Resolution
1. Implement dependency resolver with deduplication logic
2. Handle circular dependency detection
3. Add comprehensive error handling
4. Write extensive unit tests for complex dependency scenarios

### Phase 3: Solution Generation
1. Implement solution generator with subprocess calls
2. Add error handling for dotnet CLI failures
3. Write tests with mocked subprocess calls

### Phase 4: CLI and Integration
1. Implement main CLI module with argument parsing
2. Integrate all modules
3. Add end-to-end error handling
4. Write CLI tests

### Phase 5: Polish and Documentation
1. Add comprehensive error messages
2. Create usage documentation
3. Add example usage scenarios
4. Final testing and bug fixes

This plan provides a comprehensive roadmap for developing a robust, well-tested C# solution generator tool.