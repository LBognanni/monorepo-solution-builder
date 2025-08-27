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

## 🚀 GitHub Action

This tool is also available as a GitHub Action for seamless CI/CD integration:

```yaml
- uses: your-username/solution-maker@v1
  with:
    solution-name: 'MyApp.sln'
    projects: |
      src/Web/MyApp.Web.csproj
      src/API/MyApp.API.csproj
```

**Key Features:**
- ✅ **Docker-based** - Consistent environment across all runners
- ✅ **Dual modes** - Single solution or batch configuration 
- ✅ **Rich outputs** - Solutions created, file paths, project counts
- ✅ **Error handling** - Clear validation and meaningful error messages
- ✅ **Working directory support** - Run in subdirectories

For comprehensive GitHub Action documentation, examples, and usage patterns, see [README-GITHUB-ACTION.md](README-GITHUB-ACTION.md).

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

## Installation

### Prerequisites
- Python 3.7 or higher
- .NET CLI (dotnet command) installed and available in PATH

### Quick Install
```bash
git clone <repository-url>
cd solution-maker
pip install -r requirements.txt
```

## Requirements
- **Python Standard Library**: `argparse`, `xml.etree.ElementTree`, `subprocess`, `os`, `pathlib`
- **Testing**: `pytest`, `unittest.mock`

## Contributing

### Development Setup
1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Run tests: `python -m pytest tests/ -v`

### Architecture
For detailed architecture documentation, implementation details, and testing strategies, see [ARCHITECTURE.md](ARCHITECTURE.md).

### Test-Driven Development
This project follows TDD methodology. All features are implemented with comprehensive unit tests covering:
- Happy path scenarios
- Error conditions and edge cases  
- Cross-platform compatibility
- Mock-based testing for external dependencies

Run the full test suite:
```bash
python -m pytest tests/ -v
```

## License

This project uses Python standard library components and is designed to work with .NET projects via the dotnet CLI.