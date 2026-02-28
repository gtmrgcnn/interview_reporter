#!/bin/bash
# Build distribution packages for Interview Reporter

set -e

echo "=========================================="
echo "Interview Reporter - Build Distribution"
echo "=========================================="
echo

# Check Python version
python_version=$(python3 --version | awk '{print $2}')
echo "✓ Python version: $python_version"

# Check for required build tools
echo ""
echo "Checking build tools..."
pip install --upgrade build twine wheel 2>&1 | grep -i "successfully installed" || echo "✓ Build tools ready"
echo

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf build/ dist/ *.egg-info
echo "✓ Cleaned"
echo

# Build distributions
echo "Building distributions..."
python3 -m build

echo
echo "=========================================="
echo "✓ Build Complete!"
echo "=========================================="
echo

# Show build outputs
echo "Distribution files created:"
ls -lh dist/
echo

# Show installation examples
echo "Installation options:"
echo "  1. Wheel: pip install dist/interview_reporter-*.whl"
echo "  2. Source: pip install dist/interview-reporter-*.tar.gz"
echo

# Setup PyPI upload instructions
echo "To upload to PyPI:"
echo "  twine upload dist/*"
echo

echo "Done! ✓"
