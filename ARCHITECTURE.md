# Architecture Documentation

## System Overview

The C# Solution Generator is designed with a modular architecture that separates concerns for maintainability and testability. The system follows a pipeline pattern where each module has a specific responsibility in the solution generation process.

```mermaid
graph TD
    A[CLI Input] --> B[Argument Parser]
    B --> C[Input Validator]
    C --> D{Mode Selection}
    D -->|Single Mode| E[Single Solution Handler]
    D -->|Config Mode| F[Config File Parser]
    F --> G[Batch Solution Handler]
    E --> H[Dependency Resolver]
    G --> H
    H --> I[Solution Generator]
    I --> J[dotnet CLI]
    J --> K[.sln Files]
    
    style A fill:#e1f5fe
    style K fill:#e8f5e8
    style H fill:#fff3e0
    style I fill:#fff3e0
```

## Data Flow Architecture

```mermaid
sequenceDiagram
    participant CLI as CLI Input
    participant Main as Main Module
    participant Resolver as Dependency Resolver
    participant Parser as Project Parser
    participant Generator as Solution Generator
    participant Dotnet as dotnet CLI
    
    CLI->>Main: Arguments & Project Files
    Main->>Main: Validate Arguments
    Main->>Resolver: Initial Project List
    
    loop For each project
        Resolver->>Parser: Parse .csproj file
        Parser->>Resolver: Project references
        Resolver->>Resolver: Add to dependency graph
    end
    
    Resolver->>Main: Complete project set
    Main->>Generator: Solution name & projects
    Generator->>Dotnet: Create solution
    Generator->>Dotnet: Add projects with folders
    Dotnet->>Generator: Success/Error
    Generator->>Main: Result
```

## Module Structure

### 1. Main CLI Module (`main.py`)
**Purpose**: Entry point, argument parsing, orchestration, error handling

**Key Functions:**
- `parse_arguments()` - Parse command line arguments using `argparse`
- `validate_arguments()` - Validate output filename and input files
- `handle_single_mode()` - Orchestrate single solution generation
- `handle_config_mode()` - Orchestrate batch solution generation

**Responsibilities:**
- Parse command line arguments using `argparse`
- Validate output filename has `.sln` extension
- Validate all input `.csproj` files exist
- Orchestrate the dependency resolution and solution creation process
- Handle errors and provide appropriate exit codes
- Minimal business logic - delegates to other modules

### 2. Project Parser Module (`project_parser.py`)
**Purpose**: Parse .csproj XML files and extract project references

```python
def parse_project_file(project_path: str) -> List[str]:
    """Parse .csproj file and return list of relative ProjectReference paths"""
```

**Technical Details:**
- Use `xml.etree.ElementTree` (built-in XML parser)
- Extract `<ProjectReference Include="..." />` elements
- Return list of relative paths from the project references
- Handle XML parsing errors gracefully

### 3. Dependency Resolver Module (`dependency_resolver.py`)
**Purpose**: Recursively discover all project dependencies with deduplication

```python
def resolve_all_dependencies(initial_projects: List[str]) -> Set[str]:
    """Recursively resolve all dependencies and return unique set of project paths"""
```

**Algorithm Details:**
- Perform breadth-first traversal of dependency graph using a queue
- Convert relative paths to absolute paths for each project reference
- Deduplicate projects based on filename only
- Validate that all referenced project files exist
- Handle circular dependencies gracefully (avoid infinite loops)
- Return complete set of unique project paths

**Dependency Resolution Flow:**
```mermaid
graph TD
    A[Initial Projects] --> B[Work Queue]
    B --> C[Pop Project from Queue]
    C --> D[Parse Project File]
    D --> E[Extract References]
    E --> F[Resolve Relative Paths]
    F --> G{Already Processed?}
    G -->|No| H[Add to Result Set]
    G -->|Yes| I[Skip Duplicate]
    H --> J[Add to Work Queue]
    I --> K{Queue Empty?}
    J --> K
    K -->|No| C
    K -->|Yes| L[Return Complete Set]
```

### 4. Solution Generator Module (`solution_generator.py`)
**Purpose**: Interface with dotnet CLI to create solution files

```python
def create_solution(solution_name: str, projects: Set[str]) -> None:
    """Create solution file and add all projects using dotnet CLI"""
```

**Process:**
- Execute `dotnet new sln -n {solution_name} --force` to create solution file
- Group projects by solution folder based on directory structure
- Execute `dotnet sln add {project_path} --solution-folder {folder}` for each project
- Handle subprocess calls and check for errors
- Provide meaningful error messages for CLI failures

**Solution Folder Logic:**
```mermaid
graph TD
    A[Project Path] --> B[Extract Directory Path]
    B --> C{Contains 'src' folder?}
    C -->|Yes| D[Find folder between src and project]
    C -->|No| E[No Solution Folder]
    D --> F{Folder exists?}
    F -->|Yes| G[Use as Solution Folder]
    F -->|No| E
    G --> H[Group by Folder]
    E --> I[Root Level Project]
```

### 5. Path Utils Module (`path_utils.py`)
**Purpose**: Path manipulation and validation utilities

**Key Functions:**
```python
def resolve_project_reference(base_project_path: str, relative_ref: str) -> str:
    """Resolve relative project reference to absolute path"""

def validate_project_exists(path: str) -> bool:
    """Check if project file exists"""

def get_project_filename(path: str) -> str:
    """Extract filename for deduplication logic"""

def get_solution_folder(project_path: str) -> Optional[str]:
    """Extract solution folder name based on directory structure"""
```

**Features:**
- Handle relative path resolution (`../`, `./`)
- Cross-platform path handling (Windows/Unix)
- File existence validation
- Filename extraction for deduplication
- Solution folder detection from directory structure

### 6. Configuration Parser Module (`config_parser.py`)
**Purpose**: Parse and validate JSON configuration files

**Classes:**
- `SolutionConfig`: Data class for individual solution configuration
- `ConfigFile`: Main configuration parser with validation

**Validation Schema:**
```mermaid
graph TD
    A[JSON File] --> B[Parse JSON]
    B --> C[Validate Structure]
    C --> D[Check Version Field]
    C --> E[Check Solutions Array]
    E --> F[Validate Each Solution]
    F --> G[Check Name Extension]
    F --> H[Check Projects Array]
    H --> I[Validate Project Extensions]
    I --> J[Resolve Relative Paths]
    J --> K[Return ConfigFile Object]
```

## Key Data Structures

### Project Tracking
- **Primary Storage**: `Set[str]` of absolute paths to prevent duplicates
- **Work Queue**: `collections.deque` for efficient BFS traversal
- **Deduplication Key**: Project filename only (not full path)

### Dependency Graph Representation
```mermaid
graph LR
    A[ProjectA.csproj] --> B[Common.csproj]
    A --> C[Utils.csproj]
    D[ProjectB.csproj] --> B
    D --> E[Models.csproj]
    
    subgraph "Internal Representation"
        F["Set{'/abs/path/ProjectA.csproj',<br/>'/abs/path/ProjectB.csproj',<br/>'/abs/path/Common.csproj',<br/>'/abs/path/Utils.csproj',<br/>'/abs/path/Models.csproj'}"]
    end
```

### Solution Folder Organization
Projects are organized into solution folders based on directory structure:
- `src/ProjectA/ProjectA.csproj` → Root level (no folder)
- `src/Web/ProjectB/ProjectB.csproj` → **Web** folder
- `src/Assets/ProjectC/ProjectC.csproj` → **Assets** folder
- `src/Common/Utils/ProjectD/ProjectD.csproj` → **Common** folder

## Error Handling Strategy

### Custom Exception Hierarchy
```python
class ProjectNotFoundError(Exception):
    """Raised when a referenced project file cannot be found"""

class InvalidProjectFileError(Exception):
    """Raised when project file contains invalid XML or structure"""

class DotnetCliError(Exception):
    """Raised when dotnet CLI commands fail"""
```

### Error Handling Flow
```mermaid
graph TD
    A[Operation] --> B{Error Occurred?}
    B -->|No| C[Continue]
    B -->|Yes| D{Error Type}
    D -->|Validation Error| E[Exit Code 1]
    D -->|File Not Found| F[Exit Code 2]
    D -->|Dotnet CLI Error| G[Exit Code 3]
    D -->|Unexpected Error| H[Exit Code 4]
    
    E --> I[Print Clear Error Message]
    F --> I
    G --> I
    H --> I
```

### Error Handling Principles
- **Early Validation**: Check all inputs before starting dependency resolution
- **Fail Fast**: Exit immediately when any referenced project cannot be found
- **Clear Error Messages**: Indicate which specific project reference failed
- **Appropriate Exit Codes**: Non-zero exit codes for different failure modes

## Testing Strategy

### Test Architecture
```mermaid
graph TD
    A[Unit Tests] --> B[Project Parser Tests]
    A --> C[Dependency Resolver Tests]
    A --> D[Path Utils Tests]
    A --> E[Solution Generator Tests]
    A --> F[Main CLI Tests]
    A --> G[Config Parser Tests]
    
    B --> H[Mock XML Files]
    C --> I[Mock File System]
    D --> J[Cross-platform Path Testing]
    E --> K[Mock subprocess.run]
    F --> L[Mock All Dependencies]
    G --> M[Temp JSON Files]
```

### Key Test Categories

#### 1. Project Parser Tests (`test_project_parser.py`)
- Test parsing valid .csproj with multiple `<ProjectReference>` elements
- Test .csproj file with no project references
- Test error handling for invalid XML
- Test different XML namespace variations
- Test file doesn't exist error handling

#### 2. Dependency Resolver Tests (`test_dependency_resolver.py`)
- Single level dependency: A references B → should return {A, B}
- Transitive dependencies: A → B → C → should return {A, B, C}
- Diamond dependencies: A → {B,C}, B → D, C → D → should return {A, B, C, D} (D only once)
- Circular dependency handling: A → B → A should handle gracefully without infinite loop
- Duplicate detection by filename: ProjectA.csproj in different dirs treated as same project
- Missing referenced project error handling
- Relative path resolution testing

#### 3. Solution Generator Tests (`test_solution_generator.py`)
- Mock successful dotnet sln commands
- Mock dotnet CLI failure scenarios
- Verify exact command sequence: dotnet new sln, then multiple dotnet sln add
- Test solution folder assignment logic

### Mocking Strategy
- **File operations**: Use `pytest`'s `tmpdir` fixture and `mock_open`
- **Subprocess calls**: Mock `subprocess.run` for dotnet CLI
- **File existence**: Mock `os.path.exists` and `os.path.isfile`
- **Path operations**: Test with real path operations but use temp directories

### Test Organization
```
tests/
├── __init__.py
├── test_project_parser.py      # XML parsing tests
├── test_dependency_resolver.py # BFS algorithm tests
├── test_path_utils.py          # Cross-platform path tests
├── test_solution_generator.py  # dotnet CLI integration tests
├── test_main.py               # CLI argument & orchestration tests
├── test_config_parser.py      # JSON configuration tests
└── conftest.py               # pytest fixtures and test data
```

## Implementation Details

### Dependencies
- **Python Standard Library**: `argparse`, `xml.etree.ElementTree`, `subprocess`, `os`, `pathlib`, `collections`
- **Testing**: `pytest`, `unittest.mock`

### Project Structure
```
create_solution/
├── __init__.py
├── main.py                 # CLI entry point and orchestration
├── project_parser.py       # XML parsing for .csproj files
├── dependency_resolver.py  # BFS dependency graph traversal
├── solution_generator.py   # dotnet CLI integration
├── path_utils.py          # Cross-platform path utilities
├── config_parser.py       # JSON configuration parsing
└── exceptions.py          # Custom exception classes

tests/
├── __init__.py
├── test_project_parser.py
├── test_dependency_resolver.py
├── test_path_utils.py
├── test_solution_generator.py
├── test_main.py
├── test_config_parser.py
└── conftest.py

create_solution.py         # Main entry point script
setup.py                  # Package configuration
requirements.txt          # Dependencies
README.md                 # User documentation
ARCHITECTURE.md           # This file
```

## Performance Considerations

### Dependency Resolution Optimization
- **Queue-based BFS**: Avoids recursion stack limits for deep dependency trees
- **Set-based Deduplication**: O(1) duplicate detection using filename-based keys
- **Lazy Evaluation**: Only parse project files when encountered in traversal
- **Early Termination**: Skip processing if project already in result set

### Memory Usage
- **Streaming Processing**: Process one project at a time rather than loading all into memory
- **Minimal Data Storage**: Store only essential project path information
- **Efficient Collections**: Use `set` for deduplication and `deque` for queue operations

### Scalability Characteristics
- **Linear Time Complexity**: O(n) where n is total number of unique projects
- **Bounded Memory**: Memory usage scales linearly with project count
- **I/O Optimization**: Batch dotnet CLI operations where possible

This architecture provides a robust, maintainable, and testable foundation for the C# Solution Generator while handling the complexities of real-world .NET project dependencies.