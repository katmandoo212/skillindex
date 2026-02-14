#!/bin/bash
set -e

echo "Verifying project tooling..."

# Python
if command -v python &> /dev/null; then
    PYTHON_VERSION=$(python --version 2>&1)
    echo "✓ Python installed: $PYTHON_VERSION"
else
    echo "✗ Python not installed. Install from python.org"
    exit 1
fi

# pip
if command -v pip &> /dev/null; then
    echo "✓ pip installed"
else
    echo "✗ pip not installed"
    exit 1
fi

# Check virtual environment
if [ -d ".venv" ]; then
    echo "✓ Virtual environment exists at .venv/"
else
    echo "⚠ No virtual environment. Run: python -m venv .venv && source .venv/bin/activate"
fi

# Check dependencies installed
if [ -f ".venv/bin/python" ]; then
    if .venv/bin/python -c "import flask" 2>/dev/null; then
        echo "✓ Flask installed"
    else
        echo "⚠ Flask not installed. Run: pip install -e '.[dev]'"
    fi
fi

# Check dev tools
if command -v ruff &> /dev/null; then
    echo "✓ Ruff installed"
else
    echo "⚠ Ruff not installed. Run: pip install ruff"
fi

if command -v mypy &> /dev/null; then
    echo "✓ mypy installed"
else
    echo "⚠ mypy not installed. Run: pip install mypy"
fi

if command -v pytest &> /dev/null; then
    echo "✓ pytest installed"
else
    echo "⚠ pytest not installed. Run: pip install pytest"
fi

echo ""
echo "Tooling verification complete!"