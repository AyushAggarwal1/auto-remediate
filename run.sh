#!/bin/bash

# Auto-Remediation System Startup Script

echo "Starting Auto-Remediation System..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install/update dependencies
echo "Installing dependencies..."
pip install -q -r requirements.txt

# Validate environment variables
if [ ! -f ".env" ]; then
    echo "ERROR: .env file not found!"
    echo "Please copy env.example to .env and configure your credentials"
    echo "  cp env.example .env"
    exit 1
fi

# Check required environment variables
required_vars=("JIRA_SERVER" "JIRA_EMAIL" "JIRA_API_TOKEN" "OPENAI_API_KEY")
missing_vars=()

source .env

for var in "${required_vars[@]}"; do
    if [ -z "${!var}" ]; then
        missing_vars+=("$var")
    fi
done

if [ ${#missing_vars[@]} -gt 0 ]; then
    echo "ERROR: Missing required environment variables:"
    printf '  - %s\n' "${missing_vars[@]}"
    echo "Please configure these in your .env file"
    exit 1
fi

echo "Environment configured successfully!"
echo ""
echo "Starting Flask application..."
echo "Health check: http://localhost:${PORT:-5000}/health"
echo "Webhook endpoint: http://localhost:${PORT:-5000}/webhook/jira"
echo ""

# Start the application
python main.py

