#!/bin/bash
set -e

echo "Running security checks..."

# Check .env is not staged
if git diff --cached --name-only 2>/dev/null | grep -E '^\.env$|^\.env\.' | grep -v '\.example$'; then
    echo "ERROR: .env file is staged for commit!"
    exit 1
fi

# Check for common secret patterns in staged files
STAGED_FILES=$(git diff --cached --name-only --diff-filter=ACM 2>/dev/null)
if [ -n "$STAGED_FILES" ]; then
    if echo "$STAGED_FILES" | xargs grep -l -E '(password|secret|api_key|apikey|token)\s*[:=]\s*["'"'"'][^"'"'"']{8,}["'"'"']' 2>/dev/null; then
        echo "WARNING: Possible secrets found in staged files - please verify"
    fi
fi

# Check for hardcoded passwords in Python files
if find . -name "*.py" -type f -exec grep -l "password\s*=\s*['\"]" {} \; 2>/dev/null | grep -v test; then
    echo "WARNING: Possible hardcoded passwords found in Python files"
fi

# Dependency audit with pip-audit if available
if command -v pip-audit &> /dev/null; then
    echo "Checking Python dependencies..."
    pip-audit 2>/dev/null || echo "Warning: pip-audit found issues"
else
    echo "⚠ pip-audit not installed. Run: pip install pip-audit"
fi

echo "Security checks complete!"