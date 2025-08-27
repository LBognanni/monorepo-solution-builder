#!/bin/bash

set -e

# Change to working directory if specified
if [ -n "$INPUT_WORKING_DIRECTORY" ] && [ "$INPUT_WORKING_DIRECTORY" != "." ]; then
    echo "Changing to working directory: $INPUT_WORKING_DIRECTORY"
    cd "$INPUT_WORKING_DIRECTORY"
fi

# Initialize output variables
solutions_created=0
solution_files=""
total_projects=0

# Function to extract solution count and project count from output
parse_output() {
    local output="$1"
    local mode="$2"
    
    if [ "$mode" = "single" ]; then
        # Parse single mode output: "Solution 'X.sln' created successfully with N projects."
        if echo "$output" | grep -q "created successfully with"; then
            solutions_created=1
            solution_files=$(echo "$output" | sed -n "s/Solution '\([^']*\)' created successfully with \([0-9]*\) projects\./\1/p")
            total_projects=$(echo "$output" | sed -n "s/Solution '\([^']*\)' created successfully with \([0-9]*\) projects\./\2/p")
        fi
    else
        # Parse config mode output: "Batch generation completed: N solutions created with M total projects."
        if echo "$output" | grep -q "Batch generation completed"; then
            solutions_created=$(echo "$output" | sed -n "s/.*Batch generation completed: \([0-9]*\) solutions created with \([0-9]*\) total projects\./\1/p")
            total_projects=$(echo "$output" | sed -n "s/.*Batch generation completed: \([0-9]*\) solutions created with \([0-9]*\) total projects\./\2/p")
            
            # Extract solution file names from individual creation messages
            solution_files=$(echo "$output" | grep -o "'\[^']*\.sln'" | tr -d "'" | tr '\n' ' ' | sed 's/ $//')
        fi
    fi
}

# Execute based on mode
if [ "$INPUT_MODE" = "config" ]; then
    echo "🔧 Running in configuration mode with file: $INPUT_CONFIG_FILE"
    
    if [ -z "$INPUT_CONFIG_FILE" ]; then
        echo "❌ Error: config-file is required when mode is 'config'"
        exit 1
    fi
    
    if [ ! -f "$INPUT_CONFIG_FILE" ]; then
        echo "❌ Error: Configuration file not found: $INPUT_CONFIG_FILE"
        exit 1
    fi
    
    echo "📋 Configuration file contents:"
    cat "$INPUT_CONFIG_FILE"
    echo ""
    
    # Run in config mode
    output=$(python /app/create_solution.py -c "$INPUT_CONFIG_FILE" 2>&1)
    exit_code=$?
    
    echo "$output"
    
    if [ $exit_code -eq 0 ]; then
        parse_output "$output" "config"
        echo "✅ Configuration mode completed successfully"
    else
        echo "❌ Configuration mode failed with exit code: $exit_code"
        exit $exit_code
    fi

else
    echo "🔧 Running in single solution mode"
    
    if [ -z "$INPUT_SOLUTION_NAME" ]; then
        echo "❌ Error: solution-name is required when mode is 'single'"
        exit 1
    fi
    
    if [ -z "$INPUT_PROJECTS" ]; then
        echo "❌ Error: projects is required when mode is 'single'"
        exit 1
    fi
    
    # Validate solution name extension
    if [[ ! "$INPUT_SOLUTION_NAME" =~ \.sln$ ]]; then
        echo "❌ Error: solution-name must end with .sln extension"
        exit 1
    fi
    
    echo "📦 Creating solution: $INPUT_SOLUTION_NAME"
    echo "📂 Projects:"
    
    # Convert projects input to array (handle both space and newline separated)
    project_args=()
    IFS=$'\n'
    for project in $INPUT_PROJECTS; do
        # Split by spaces as well
        IFS=' '
        for proj in $project; do
            if [ -n "$proj" ]; then
                echo "   - $proj"
                project_args+=("$proj")
            fi
        done
    done
    
    # Run in single mode
    output=$(python /app/create_solution.py -o "$INPUT_SOLUTION_NAME" "${project_args[@]}" 2>&1)
    exit_code=$?
    
    echo "$output"
    
    if [ $exit_code -eq 0 ]; then
        parse_output "$output" "single"
        echo "✅ Single solution mode completed successfully"
    else
        echo "❌ Single solution mode failed with exit code: $exit_code"
        exit $exit_code
    fi
fi

# Set GitHub Action outputs
echo "solutions-created=$solutions_created" >> $GITHUB_OUTPUT
echo "solution-files=$solution_files" >> $GITHUB_OUTPUT  
echo "total-projects=$total_projects" >> $GITHUB_OUTPUT

echo ""
echo "📊 Action Results:"
echo "   Solutions Created: $solutions_created"
echo "   Solution Files: $solution_files"
echo "   Total Projects: $total_projects"