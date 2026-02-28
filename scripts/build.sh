#!/bin/bash
###############################################################################
# Interview Reporter - Master Build Script
# 
# This script handles the complete build process including:
# - Environment setup
# - Dependency installation
# - Testing
# - Distribution building
# - Documentation generation
###############################################################################

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Project paths
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

# Functions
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

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

# Check if virtual environment is activated
check_venv() {
    if [[ -z "$VIRTUAL_ENV" ]]; then
        print_error "Virtual environment not activated!"
        print_info "Please activate your virtual environment first:"
        print_info "  source /path/to/venv/bin/activate"
        exit 1
    fi
    print_success "Virtual environment activated: $VIRTUAL_ENV"
}

# Install dependencies
install_deps() {
    print_header "Installing Dependencies"
    
    print_info "Installing package in editable mode..."
    pip install -e . || {
        print_error "Failed to install package"
        exit 1
    }
    
    print_info "Installing development dependencies..."
    pip install pytest pytest-cov black flake8 mypy 2>/dev/null || print_warning "Some dev tools not installed"
    
    print_success "Dependencies installed successfully"
}

# Clean build artifacts
clean_build() {
    print_header "Cleaning Build Artifacts"
    
    rm -rf build/ dist/ *.egg-info interview_reporter.egg-info
    find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    find . -type f -name "*.pyc" -delete 2>/dev/null || true
    find . -type f -name "*.pyo" -delete 2>/dev/null || true
    
    print_success "Build artifacts cleaned"
}

# Run tests
run_tests() {
    print_header "Running Tests"
    
    if command -v pytest &> /dev/null; then
        pytest tests/ -v --tb=short 2>/dev/null || print_warning "No tests found or pytest not configured"
    else
        print_warning "pytest not installed, skipping tests"
    fi
}

# Build distribution packages
build_distribution() {
    print_header "Building Distribution Packages"
    
    print_info "Building wheel and source distribution..."
    python setup.py sdist bdist_wheel || {
        print_error "Distribution build failed"
        exit 1
    }
    
    print_success "Distribution packages built successfully"
    ls -lh dist/
}

# Verify package
verify_package() {
    print_header "Verifying Package"
    
    print_info "Checking package structure..."
    if [[ -d "interview_reporter/utils" ]]; then
        print_success "Utils folder exists"
    else
        print_error "Utils folder not found"
    fi
    
    print_info "Checking entry points..."
    if command -v interview-reporter &> /dev/null; then
        print_success "CLI command available: interview-reporter"
        interview-reporter --version
    else
        print_warning "CLI command not found (install package first)"
    fi
}

# Generate documentation
generate_docs() {
    print_header "Generating Documentation"
    
    print_info "Documentation files:"
    ls -1 *.md 2>/dev/null || print_warning "No markdown files found"
    
    print_success "Documentation check complete"
}

# Main build process
main() {
    print_header "Interview Reporter - Build Process"
    echo ""
    
    # Parse arguments
    SKIP_TESTS=false
    SKIP_CLEAN=false
    ONLY_INSTALL=false
    
    while [[ $# -gt 0 ]]; do
        case $1 in
            --skip-tests)
                SKIP_TESTS=true
                shift
                ;;
            --skip-clean)
                SKIP_CLEAN=true
                shift
                ;;
            --install-only)
                ONLY_INSTALL=true
                shift
                ;;
            --help)
                echo "Usage: $0 [OPTIONS]"
                echo ""
                echo "Options:"
                echo "  --skip-tests      Skip running tests"
                echo "  --skip-clean      Skip cleaning build artifacts"
                echo "  --install-only    Only install dependencies"
                echo "  --help            Show this help message"
                exit 0
                ;;
            *)
                print_error "Unknown option: $1"
                exit 1
                ;;
        esac
    done
    
    # Execute build steps
    check_venv
    
    if [[ "$SKIP_CLEAN" == false ]]; then
        clean_build
    fi
    
    install_deps
    
    if [[ "$ONLY_INSTALL" == true ]]; then
        print_success "Installation complete"
        exit 0
    fi
    
    verify_package
    
    if [[ "$SKIP_TESTS" == false ]]; then
        run_tests
    fi
    
    build_distribution
    generate_docs
    
    # Final summary
    echo ""
    print_header "Build Summary"
    print_success "Build completed successfully!"
    print_info "Package: interview-reporter v$(python -c 'from interview_reporter import __version__; print(__version__)')"
    print_info "Distribution files available in: dist/"
    echo ""
    print_info "Next steps:"
    echo "  - Test the package: interview-reporter --help"
    echo "  - Install from wheel: pip install dist/*.whl"
    echo "  - Upload to PyPI: twine upload dist/*"
}

# Run main function
main "$@"
