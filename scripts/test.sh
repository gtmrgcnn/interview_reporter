#!/bin/bash
###############################################################################
# Interview Reporter - Test Runner
# 
# Runs tests with various options for coverage, verbosity, etc.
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

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

# Check if pytest is installed
if ! command -v pytest &> /dev/null; then
    print_error "pytest is not installed"
    print_info "Install it with: pip install pytest pytest-cov"
    exit 1
fi

# Parse arguments
RUN_COVERAGE=false
VERBOSE=false
SPECIFIC_TEST=""

while [[ $# -gt 0 ]]; do
    case $1 in
        --coverage|-c)
            RUN_COVERAGE=true
            shift
            ;;
        --verbose|-v)
            VERBOSE=true
            shift
            ;;
        --test|-t)
            SPECIFIC_TEST="$2"
            shift 2
            ;;
        --help|-h)
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  -c, --coverage      Run with coverage report"
            echo "  -v, --verbose       Verbose output"
            echo "  -t, --test FILE     Run specific test file"
            echo "  -h, --help          Show this help"
            exit 0
            ;;
        *)
            print_error "Unknown option: $1"
            exit 1
            ;;
    esac
done

# Build pytest command
PYTEST_CMD="pytest"

if [[ -n "$SPECIFIC_TEST" ]]; then
    PYTEST_CMD="$PYTEST_CMD $SPECIFIC_TEST"
else
    # Create tests directory if it doesn't exist
    if [[ ! -d "tests" ]]; then
        print_info "Creating tests directory..."
        mkdir -p tests
        
        # Create a sample test file
        cat > tests/test_import.py << 'EOF'
"""Basic import tests for interview_reporter package."""

def test_import_package():
    """Test that the package can be imported."""
    import interview_reporter
    assert interview_reporter.__version__

def test_import_utils():
    """Test that utils can be imported."""
    from interview_reporter.utils import Config, OllamaClient
    assert Config
    assert OllamaClient

def test_import_modules():
    """Test that main modules can be imported."""
    from interview_reporter import (
        TranscriptExtractor,
        SpeakerDiarization,
        CandidateJSONGenerator,
        ReportGenerator
    )
    assert TranscriptExtractor
    assert SpeakerDiarization
    assert CandidateJSONGenerator
    assert ReportGenerator
EOF
        print_success "Created sample test file"
    fi
    
    PYTEST_CMD="$PYTEST_CMD tests/"
fi

if [[ "$VERBOSE" == true ]]; then
    PYTEST_CMD="$PYTEST_CMD -v"
fi

if [[ "$RUN_COVERAGE" == true ]]; then
    PYTEST_CMD="$PYTEST_CMD --cov=interview_reporter --cov-report=html --cov-report=term"
fi

# Run tests
print_info "Running tests..."
echo "Command: $PYTEST_CMD"
echo ""

$PYTEST_CMD

echo ""
if [[ "$RUN_COVERAGE" == true ]]; then
    print_success "Test coverage report generated in: htmlcov/index.html"
fi

print_success "Tests complete!"
