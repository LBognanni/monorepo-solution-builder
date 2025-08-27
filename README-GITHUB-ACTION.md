# C# Solution Generator - GitHub Action

Transform your monorepo CI/CD workflows with automatic .NET solution generation! This GitHub Action automatically discovers project dependencies and creates organized solution files, perfect for team-specific builds, PR validation, and release automation.

## 🚀 Quick Start

### Single Solution Mode
```yaml
- name: Generate solution
  uses: your-username/solution-maker@v1
  with:
    solution-name: 'MyApp.sln'
    projects: |
      src/Web/MyApp.Web.csproj
      src/API/MyApp.API.csproj
```

### Configuration File Mode  
```yaml
- name: Generate team solutions
  uses: your-username/solution-maker@v1
  with:
    mode: 'config'
    config-file: '.github/solutions.json'
```

## 📋 Inputs

| Input | Description | Required | Default |
|-------|-------------|----------|---------|
| `mode` | Operation mode: `single` or `config` | No | `single` |
| `solution-name` | Output solution file name (must end with .sln) | Yes* | - |
| `projects` | Space or newline separated list of .csproj files | Yes* | - |
| `config-file` | Path to JSON configuration file | Yes** | - |
| `working-directory` | Working directory to run the action in | No | `.` |

*Required for single mode  
**Required for config mode

## 📤 Outputs

| Output | Description |
|--------|-------------|
| `solutions-created` | Number of solution files created |
| `solution-files` | Space-separated list of created solution file paths |
| `total-projects` | Total number of projects included across all solutions |

## 🔧 Configuration File Format

Create a JSON configuration file for batch solution generation:

```json
{
    "version": "1.0.0",
    "solutions": [
        {
            "name": "frontend-team.sln",
            "projects": [
                "src/Web/MyApp.Web.csproj",
                "src/Shared/MyApp.Shared.csproj"
            ]
        },
        {
            "name": "backend-team.sln", 
            "projects": [
                "src/API/MyApp.API.csproj",
                "src/Services/MyApp.Services.csproj",
                "src/Shared/MyApp.Shared.csproj"
            ]
        },
        {
            "name": "full-stack.sln",
            "projects": [
                "src/Web/MyApp.Web.csproj",
                "src/API/MyApp.API.csproj"
            ]
        }
    ]
}
```

## 🎯 Real-World Examples

### Pull Request Validation
Create focused solutions for PR builds:

```yaml
name: PR Solution Generation
on: 
  pull_request:
    paths: 
      - 'src/**/*.csproj'

jobs:
  generate-pr-solutions:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        
      - name: Generate PR solution
        id: solution
        uses: your-username/solution-maker@v1
        with:
          solution-name: 'pr-${{ github.event.number }}.sln'
          projects: |
            src/Web/*.csproj
            src/API/*.csproj
            
      - name: Build PR solution
        run: dotnet build pr-${{ github.event.number }}.sln
        
      - name: Upload solution artifact
        uses: actions/upload-artifact@v4
        with:
          name: pr-solution-${{ github.event.number }}
          path: 'pr-${{ github.event.number }}.sln'
          
      - name: Comment PR
        uses: actions/github-script@v7
        with:
          script: |
            github.rest.issues.createComment({
              issue_number: context.issue.number,
              owner: context.repo.owner,
              repo: context.repo.repo,
              body: `🎯 Generated PR solution with ${{ steps.solution.outputs.total-projects }} projects`
            })
```

### Team-Specific CI/CD
Generate solutions for different teams:

```yaml
name: Team Solutions
on:
  push:
    branches: [main, develop]

jobs:
  generate-team-solutions:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        
      - name: Generate team solutions
        id: solutions
        uses: your-username/solution-maker@v1
        with:
          mode: 'config'
          config-file: '.github/team-solutions.json'
          
      - name: Build all solutions
        run: |
          for sln in ${{ steps.solutions.outputs.solution-files }}; do
            echo "Building $sln"
            dotnet build "$sln" --configuration Release
          done
          
      - name: Package solutions
        uses: actions/upload-artifact@v4
        with:
          name: team-solutions-${{ github.sha }}
          path: '*.sln'
          
      - name: Notify teams
        run: |
          echo "Generated ${{ steps.solutions.outputs.solutions-created }} solutions"
          echo "Total projects: ${{ steps.solutions.outputs.total-projects }}"
```

### Release Solution Packaging
Create production solutions for releases:

```yaml
name: Release Solutions
on:
  release:
    types: [published]

jobs:
  release-solutions:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        
      - name: Generate release solution
        uses: your-username/solution-maker@v1
        with:
          solution-name: 'release-${{ github.ref_name }}.sln'
          projects: 'src/Production/**/*.csproj'
          
      - name: Build release solution
        run: dotnet build release-${{ github.ref_name }}.sln --configuration Release
        
      - name: Upload to release
        uses: actions/upload-release-asset@v1
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        with:
          upload_url: ${{ github.event.release.upload_url }}
          asset_path: release-${{ github.ref_name }}.sln
          asset_name: release-${{ github.ref_name }}.sln
          asset_content_type: application/octet-stream
```

### Multi-Environment Solutions
Generate environment-specific solutions:

```yaml
name: Environment Solutions
on:
  workflow_dispatch:
    inputs:
      environment:
        description: 'Target environment'
        required: true
        default: 'staging'
        type: choice
        options:
        - staging
        - production

jobs:
  environment-solutions:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        
      - name: Generate environment solution
        id: solution
        uses: your-username/solution-maker@v1
        with:
          mode: 'config'
          config-file: '.github/environments/${{ github.event.inputs.environment }}-solutions.json'
          
      - name: Deploy solutions
        run: |
          echo "Deploying ${{ steps.solution.outputs.solutions-created }} solutions to ${{ github.event.inputs.environment }}"
          # Add your deployment logic here
```

### Matrix Build with Different Solutions
Generate solutions and build across multiple configurations:

```yaml
name: Matrix Solution Build
on: push

jobs:
  generate-solutions:
    runs-on: ubuntu-latest
    outputs:
      solutions: ${{ steps.solution.outputs.solution-files }}
    steps:
      - uses: actions/checkout@v4
      - name: Generate solutions
        id: solution
        uses: your-username/solution-maker@v1
        with:
          mode: 'config'
          config-file: '.github/matrix-solutions.json'
      - uses: actions/upload-artifact@v4
        with:
          name: solutions
          path: '*.sln'
          
  build-solutions:
    needs: generate-solutions
    runs-on: ubuntu-latest
    strategy:
      matrix:
        dotnet: ['6.0', '7.0', '8.0']
        solution: ${{ fromJSON(needs.generate-solutions.outputs.solutions) }}
    steps:
      - uses: actions/checkout@v4
      - uses: actions/download-artifact@v4
        with:
          name: solutions
      - uses: actions/setup-dotnet@v4
        with:
          dotnet-version: ${{ matrix.dotnet }}
      - name: Build ${{ matrix.solution }}
        run: dotnet build ${{ matrix.solution }} --configuration Release
```

## 💡 Pro Tips

### 1. **Use Path Filtering**
Only run the action when project files change:
```yaml
on:
  push:
    paths:
      - 'src/**/*.csproj'
      - '.github/solutions.json'
```

### 2. **Cache Dependencies** 
Cache NuGet packages for faster builds:
```yaml
- uses: actions/cache@v4
  with:
    path: ~/.nuget/packages
    key: ${{ runner.os }}-nuget-${{ hashFiles('**/*.csproj') }}
```

### 3. **Conditional Solution Generation**
Generate different solutions based on conditions:
```yaml
- name: Generate solution
  uses: your-username/solution-maker@v1
  with:
    solution-name: ${{ github.event_name == 'pull_request' && 'pr.sln' || 'main.sln' }}
    projects: ${{ github.event_name == 'pull_request' && 'src/Web/*.csproj' || 'src/**/*.csproj' }}
```

### 4. **Working Directory Support**
Run the action in a specific directory:
```yaml
- uses: your-username/solution-maker@v1
  with:
    working-directory: './backend'
    solution-name: 'backend.sln'
    projects: 'src/**/*.csproj'
```

## 🔧 Action Outputs Usage

Use action outputs in subsequent steps:

```yaml
- name: Generate solutions
  id: gen
  uses: your-username/solution-maker@v1
  with:
    mode: 'config'
    config-file: '.github/solutions.json'
    
- name: Process results
  run: |
    echo "Created ${{ steps.gen.outputs.solutions-created }} solutions"
    echo "Solutions: ${{ steps.gen.outputs.solution-files }}"
    echo "Total projects: ${{ steps.gen.outputs.total-projects }}"
    
    # Save to environment file
    echo "SOLUTION_COUNT=${{ steps.gen.outputs.solutions-created }}" >> $GITHUB_ENV
    echo "PROJECT_COUNT=${{ steps.gen.outputs.total-projects }}" >> $GITHUB_ENV
```

## 🛠️ Local Testing

Test the action locally using [act](https://github.com/nektos/act):

```bash
# Install act
curl https://raw.githubusercontent.com/nektos/act/master/install.sh | sudo bash

# Test single mode
act -j test-single -s GITHUB_TOKEN=your_token

# Test config mode
act -j test-config -s GITHUB_TOKEN=your_token
```

## 🐛 Troubleshooting

### Common Issues

**1. "config-file is required when mode is 'config'"**
- Ensure you specify `config-file` input when using `mode: 'config'`

**2. "solution-name must end with .sln extension"**
- Always include the `.sln` extension in your solution name

**3. "Configuration file not found"** 
- Verify the config file path is correct relative to repository root
- Use `working-directory` if the file is in a subdirectory

**4. "Project file not found"**
- Ensure all project paths in your config are correct
- Use relative paths from the repository root

### Debug Mode

Enable debug logging by setting `ACTIONS_STEP_DEBUG=true` in your repository secrets.

## 📦 Action Marketplace

This action is available on the GitHub Marketplace as:
```yaml
uses: your-username/solution-maker@v1
```

Or pin to a specific version:
```yaml
uses: your-username/solution-maker@v1.0.0
```

## 🤝 Contributing

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed technical documentation and [README.md](README.md) for local development setup.

## 🔗 Related Actions

Pair this action with other useful workflow actions:
- [actions/setup-dotnet](https://github.com/actions/setup-dotnet) - Setup .NET SDK
- [actions/upload-artifact](https://github.com/actions/upload-artifact) - Upload solution files
- [dorny/paths-filter](https://github.com/dorny/paths-filter) - Conditional execution based on file changes

---

🎯 **Transform your .NET monorepo workflows with automatic solution generation!**