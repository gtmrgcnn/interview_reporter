#!/bin/bash
###############################################################################
# Interview Reporter - Installation Script
# 
# Easy installation script for users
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

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_header "Interview Reporter - Installation"

# Check Python
print_info "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed"
    print_info "Please install Python 3.8 or higher"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
print_success "Found Python $PYTHON_VERSION"

# Check pip
print_info "Checking pip..."
if ! command -v pip3 &> /dev/null && ! command -v pip &> /dev/null; then
    print_error "pip is not installed"
    print_info "Please install pip: sudo apt-get install python3-pip"
    exit 1
fi
print_success "pip is available"

# Check if virtual environment is activated
if [[ -z "$VIRTUAL_ENV" ]]; then
    print_warning "No virtual environment detected"
    print_info "Recommended: Create a virtual environment first"
    echo ""
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        print_info "Installation cancelled"
        print_info "Create a virtual environment:"
        print_info "  python3 -m venv venv"
        print_info "  source venv/bin/activate"
        print_info "  ./scripts/install.sh"
        exit 0
    fi
else
    print_success "Virtual environment active: $VIRTUAL_ENV"
fi

# Upgrade pip
print_info "Upgrading pip..."
pip install --upgrade pip --quiet

# Install package
print_header "Installing Interview Reporter"

print_info "Installing package and dependencies..."
pip install -e . || {
    print_error "Installation failed"
    exit 1
}

print_success "Package installed successfully"

# Verify installation
print_header "Verifying Installation"

if command -v interview-reporter &> /dev/null; then
    print_success "CLI command is available"
    VERSION=$(interview-reporter --version 2>&1)
    print_info "Version: $VERSION"
else
    print_error "CLI command not found"
    print_info "Try: pip install -e ."
    exit 1
fi

# Check system dependencies
print_header "System Dependencies Check"

# Check Ollama
if command -v ollama &> /dev/null; then
    print_success "Ollama is installed"
    
    # Check if llama3.2 model is available
    if ollama list 2>/dev/null | grep -q "llama3.2"; then
        print_success "llama3.2 model is available"
    else
        print_warning "llama3.2 model not found"
        print_info "Pull the model with: ollama pull llama3.2"
    fi
else
    print_warning "Ollama is not installed"
    print_info "Install from: https://ollama.ai/"
    print_info "Required for LLM-based analysis"
fi

# Check ffmpeg (for video processing)
if command -v ffmpeg &> /dev/null; then
    print_success "ffmpeg is installed (for video processing)"
else
    print_warning "ffmpeg is not installed"
    print_info "Install for MP4 transcription support:"
    print_info "  Ubuntu/Debian: sudo apt-get install ffmpeg"
    print_info "  macOS: brew install ffmpeg"
fi

# Installation complete
print_header "Installation Complete!"
echo ""
print_success "Interview Reporter is ready to use!"
echo ""
print_info "Quick Start:"
echo "  1. Check version:    interview-reporter --version"
echo "  2. Show help:        interview-reporter --help"
echo "  3. Check system:     interview-reporter check"
echo ""
print_info "Complete Workflow:"
echo "  interview-reporter workflow \\"
echo "    --videos ./videos \\"
echo "    --resumes ./resumes \\"
echo "    --jd ./job_description.txt \\"
echo "    --output ./reports"
echo ""
print_info "Documentation:"
echo "  README.md           - Complete guide"
echo "  QUICKSTART.md       - Quick start guide"
echo "  INSTALLATION.md     - Installation details"
echo ""
print_info "Need help? Check the documentation or run: interview-reporter --help"
