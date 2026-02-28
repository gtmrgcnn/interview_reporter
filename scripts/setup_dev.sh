#!/bin/bash
###############################################################################
# Interview Reporter - Development Environment Setup
# 
# Sets up a complete development environment with all dependencies
###############################################################################

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

print_header() {
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}  $1${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

print_header "Interview Reporter - Development Environment Setup"

# Check Python version
print_info "Checking Python version..."
PYTHON_VERSION=$(python --version 2>&1 | awk '{print $2}')
print_success "Python version: $PYTHON_VERSION"

# Check if virtual environment is activated
if [[ -z "$VIRTUAL_ENV" ]]; then
    print_error "Virtual environment not activated!"
    print_info "Please activate your virtual environment first:"
    print_info "  source /path/to/venv/bin/activate"
    exit 1
fi
print_success "Virtual environment: $VIRTUAL_ENV"

# Upgrade pip
print_header "Upgrading pip"
pip install --upgrade pip
print_success "pip upgraded"

# Install package in editable mode
print_header "Installing Package (Editable Mode)"
pip install -e .
print_success "Package installed in editable mode"

# Install development dependencies
print_header "Installing Development Dependencies"

print_info "Installing testing tools..."
pip install pytest pytest-cov pytest-mock || true

print_info "Installing code quality tools..."
pip install black flake8 pylint autopep8 || true

print_info "Installing type checking..."
pip install mypy || true

print_info "Installing documentation tools..."
pip install sphinx sphinx-rtd-theme || true

print_info "Installing build tools..."
pip install build twine wheel setuptools || true

print_success "Development dependencies installed"

# Install system dependencies (check only)
print_header "System Dependencies Check"

check_command() {
    if command -v $1 &> /dev/null; then
        print_success "$1 is installed"
    else
        print_error "$1 is NOT installed"
        echo "  Please install: $2"
    fi
}

check_command "ffmpeg" "sudo apt-get install ffmpeg (Ubuntu/Debian) or brew install ffmpeg (macOS)"
check_command "git" "sudo apt-get install git"

# Check Ollama
if command -v ollama &> /dev/null; then
    print_success "Ollama is installed"
    print_info "Checking Ollama models..."
    ollama list 2>/dev/null || print_info "No models installed yet"
else
    print_error "Ollama is NOT installed"
    print_info "Install from: https://ollama.ai/"
fi

# Create necessary directories
print_header "Creating Project Directories"
mkdir -p tests reports output transcripts resumes
print_success "Directories created"

# Setup git hooks (if git is available)
if command -v git &> /dev/null && [[ -d .git ]]; then
    print_header "Setting Up Git Hooks"
    
    # Create pre-commit hook
    cat > .git/hooks/pre-commit << 'EOF'
#!/bin/bash
# Pre-commit hook for code quality checks

echo "Running code quality checks..."

# Run black for formatting check
if command -v black &> /dev/null; then
    black --check interview_reporter/ || {
        echo "Code formatting issues found. Run: black interview_reporter/"
        exit 1
    }
fi

# Run flake8 for linting
if command -v flake8 &> /dev/null; then
    flake8 interview_reporter/ --max-line-length=120 || {
        echo "Linting issues found."
        exit 1
    }
fi

echo "✓ Code quality checks passed"
EOF
    chmod +x .git/hooks/pre-commit
    print_success "Git hooks installed"
fi

# Verify installation
print_header "Verification"

print_info "Checking CLI availability..."
if command -v interview-reporter &> /dev/null; then
    print_success "CLI command is available"
    interview-reporter --version
else
    print_error "CLI command not found"
    print_info "Try reinstalling: pip install -e ."
fi

# Print summary
print_header "Development Environment Ready!"
echo ""
print_success "Setup complete! You can now start developing."
echo ""
print_info "Useful commands:"
echo "  interview-reporter --help       - Show CLI help"
echo "  pytest tests/                   - Run tests"
echo "  black interview_reporter/       - Format code"
echo "  flake8 interview_reporter/      - Lint code"
echo "  python -m interview_reporter    - Run as module"
echo ""
print_info "Build scripts available in scripts/:"
echo "  ./scripts/build.sh              - Full build process"
echo "  ./scripts/clean.sh              - Clean artifacts"
echo "  ./scripts/test.sh               - Run tests"
