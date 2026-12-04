#!/usr/bin/env bash

# Setup script for needles tools

set -e

echo "Setting up python environment"
echo ""

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $PYTHON_VERSION"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo ""
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip setuptools wheel  # > /dev/null 2>&1
echo "✓ pip upgraded"

# Install requirements
echo ""
echo "Installing dependencies..."
pip install --only-binary :all: -r requirements.txt 2>&1 | grep -E '(Successfully|ERROR|error|Collecting)' || pip install -r requirements.txt
echo "✓ Dependencies installed"

# Verify installation
echo ""
echo "Verifying packages installation..."
pip check
python -c "import yaml, json, matplotlib, PIL; print('check successful'); "
echo ""
echo "Setup complete!"
echo ""
echo "To activate  venv run: source venv/bin/activate"
echo "To exit from venv run: deactivate"
echo "***"
