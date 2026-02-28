#!/bin/bash
# Build standalone executable with PyInstaller

set -e

echo "=========================================="
echo "Interview Reporter - Build Executable"
echo "=========================================="
echo

# Check if PyInstaller is installed
if ! python3 -c "import PyInstaller" 2>/dev/null; then
    echo "Installing PyInstaller..."
    pip install PyInstaller
fi

echo "✓ PyInstaller ready"
echo

# Determine OS
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
    EXTENSION=""
elif [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macos"
    EXTENSION=""
else
    OS="windows"
    EXTENSION=".exe"
fi

echo "Building for: $OS"
echo

# Build executable
echo "Building standalone executable..."
pyinstaller \
    --onefile \
    --name "interview-reporter" \
    --add-data "interview_reporter:interview_reporter" \
    interview_reporter/__main__.py

echo "✓ Build complete!"
echo

# Show output location
EXE_PATH="dist/interview-reporter${EXTENSION}"
if [ -f "$EXE_PATH" ]; then
    echo "Executable created: $EXE_PATH"
    echo "File size: $(du -h $EXE_PATH | cut -f1)"
    echo
    echo "Test the executable:"
    echo "  $EXE_PATH --help"
    echo "  $EXE_PATH check"
else
    echo "⚠ Executable not found at $EXE_PATH"
fi

echo
echo "=========================================="
echo "Done! ✓"
echo "=========================================="
