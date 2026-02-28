#!/bin/bash
###############################################################################
# Interview Reporter - Clean Build Artifacts
# 
# Removes all build artifacts, cache files, and temporary files
###############################################################################

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

echo -e "${YELLOW}Cleaning build artifacts...${NC}"

# Remove build directories
rm -rf build/ dist/ *.egg-info interview_reporter.egg-info
echo -e "${GREEN}✓ Removed build directories${NC}"

# Remove Python cache
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find . -type f -name "*.pyc" -delete 2>/dev/null || true
find . -type f -name "*.pyo" -delete 2>/dev/null || true
find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
echo -e "${GREEN}✓ Removed Python cache files${NC}"

# Remove pytest cache
rm -rf .pytest_cache/ .coverage htmlcov/ 2>/dev/null || true
echo -e "${GREEN}✓ Removed test artifacts${NC}"

# Remove mypy cache
rm -rf .mypy_cache/ 2>/dev/null || true
echo -e "${GREEN}✓ Removed type checking cache${NC}"

# Remove temporary files
find . -type f -name "*~" -delete 2>/dev/null || true
find . -type f -name "*.swp" -delete 2>/dev/null || true
find . -type f -name ".DS_Store" -delete 2>/dev/null || true
echo -e "${GREEN}✓ Removed temporary files${NC}"

echo ""
echo -e "${GREEN}✓ Clean complete!${NC}"
