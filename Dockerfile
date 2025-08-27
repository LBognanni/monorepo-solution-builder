# Use official Python image with .NET SDK
FROM mcr.microsoft.com/dotnet/sdk:8.0

# Install Python and pip
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    && rm -rf /var/lib/apt/lists/*

# Create symbolic link for python
RUN ln -s /usr/bin/python3 /usr/bin/python

# Set working directory
WORKDIR /app

# Create virtual environment and activate it
RUN python3 -m venv /app/venv
ENV PATH="/app/venv/bin:$PATH"

# Copy Python requirements and install dependencies in virtual environment
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the solution generator code
COPY create_solution/ ./create_solution/
COPY create_solution.py .

# Copy the action entry script
COPY entrypoint.sh .
RUN chmod +x entrypoint.sh

# Set the entry point
ENTRYPOINT ["/app/entrypoint.sh"]