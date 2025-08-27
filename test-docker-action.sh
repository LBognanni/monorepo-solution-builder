#!/bin/bash

echo "🐳 Testing Docker Action Implementation"
echo "====================================="

# Clean up any previous test files
rm -rf test_docker/ *.sln

# Create test project structure
echo "📁 Creating test project structure..."
mkdir -p test_docker/web test_docker/api test_docker/common

# Create test project files
cat > test_docker/web/Web.csproj << 'EOF'
<?xml version="1.0" encoding="utf-8"?>
<Project Sdk="Microsoft.NET.Sdk.Web">
  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
  </PropertyGroup>
  <ItemGroup>
    <ProjectReference Include="../common/Common.csproj" />
  </ItemGroup>
</Project>
EOF

cat > test_docker/api/API.csproj << 'EOF'
<?xml version="1.0" encoding="utf-8"?>
<Project Sdk="Microsoft.NET.Sdk.Web">
  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
  </PropertyGroup>
  <ItemGroup>
    <ProjectReference Include="../common/Common.csproj" />
  </ItemGroup>
</Project>
EOF

cat > test_docker/common/Common.csproj << 'EOF'
<?xml version="1.0" encoding="utf-8"?>
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
  </PropertyGroup>
</Project>
EOF

echo "✅ Created test projects"

# Test 1: Single mode
echo ""
echo "🧪 Test 1: Docker Action - Single Mode"
echo "======================================"

# Get absolute path that works with Docker
WORK_DIR="$(cd "$(pwd)" && pwd)"
if [[ "$WORK_DIR" =~ ^/[c-z]/ ]]; then
    # Git Bash on Windows - convert to Windows Docker path format
    WORK_DIR="$(echo "$WORK_DIR" | sed 's|^/\([c-z]\)/|\1:/|')"
fi

docker run --rm \
    -e INPUT_MODE="single" \
    -e INPUT_SOLUTION_NAME="docker-single.sln" \
    -e INPUT_PROJECTS="test_docker/web/Web.csproj test_docker/api/API.csproj" \
    -e GITHUB_OUTPUT="/tmp/github_output" \
    -v "${WORK_DIR}:/github/workspace" \
    -w "/github/workspace" \
    solution-maker-action

if [ -f "docker-single.sln" ]; then
    echo "✅ Docker single mode: Solution created"
    echo "📄 First 10 lines:"
    head -n 10 docker-single.sln
else
    echo "❌ Docker single mode: Solution not created"
    exit 1
fi

# Test 2: Config mode  
echo ""
echo "🧪 Test 2: Docker Action - Config Mode"
echo "====================================="

# Create config file
cat > docker-config.json << 'EOF'
{
    "version": "1.0.0",
    "solutions": [
        {
            "name": "docker-web.sln",
            "projects": ["test_docker/web/Web.csproj"]
        },
        {
            "name": "docker-api.sln",
            "projects": ["test_docker/api/API.csproj"]
        }
    ]
}
EOF

docker run --rm \
    -e INPUT_MODE="config" \
    -e INPUT_CONFIG_FILE="docker-config.json" \
    -e GITHUB_OUTPUT="/tmp/github_output" \
    -v "${WORK_DIR}:/github/workspace" \
    -w "/github/workspace" \
    solution-maker-action

if [ -f "docker-web.sln" ] && [ -f "docker-api.sln" ]; then
    echo "✅ Docker config mode: Both solutions created"
else
    echo "❌ Docker config mode: Solutions not created"
    echo "Files in directory:"
    ls -la *.sln
    exit 1
fi

# Test 3: Error handling
echo ""
echo "🧪 Test 3: Docker Action - Error Handling"
echo "========================================"

# Test invalid solution name (should fail)
if docker run --rm \
    -e INPUT_MODE="single" \
    -e INPUT_SOLUTION_NAME="invalid.txt" \
    -e INPUT_PROJECTS="test_docker/web/Web.csproj" \
    -e GITHUB_OUTPUT="/tmp/github_output" \
    -v "${WORK_DIR}:/github/workspace" \
    -w "/github/workspace" \
    solution-maker-action 2>/dev/null; then
    echo "❌ Should have failed with invalid solution name"
    exit 1
else
    echo "✅ Docker error handling: Correctly rejected invalid solution name"
fi

echo ""
echo "🎉 Docker Action Tests Completed Successfully!"
echo "============================================="
echo "✅ Single mode: Working"
echo "✅ Config mode: Working"
echo "✅ Error handling: Working"
echo ""
echo "Generated files:"
ls -la *.sln

# Clean up
echo ""
echo "🧹 Cleaning up..."
rm -rf test_docker/ *.sln docker-config.json

echo "🚀 Docker action ready for deployment!"