# Build Scripts

This directory contains build and utility scripts for the Interview Reporter project.

## Available Scripts

### 🔨 build.sh
**Master build script** - Handles the complete build process

```bash
./scripts/build.sh [OPTIONS]
```

**Options:**
- `--skip-tests` - Skip running tests
- `--skip-clean` - Skip cleaning build artifacts
- `--install-only` - Only install dependencies
- `--help` - Show help message

**What it does:**
1. Checks virtual environment
2. Cleans build artifacts
3. Installs dependencies
4. Verifies package structure
5. Runs tests
6. Builds distribution packages
7. Generates documentation

**Example:**
```bash
# Full build
./scripts/build.sh

# Build without tests
./scripts/build.sh --skip-tests

# Just install dependencies
./scripts/build.sh --install-only
```

---

### 🧹 clean.sh
**Clean build artifacts** - Removes all build files and caches

```bash
./scripts/clean.sh
```

**What it removes:**
- Build directories (`build/`, `dist/`, `*.egg-info`)
- Python cache (`__pycache__/`, `*.pyc`, `*.pyo`)
- Test artifacts (`.pytest_cache/`, `.coverage`)
- Type checking cache (`.mypy_cache/`)
- Temporary files (`*~`, `*.swp`, `.DS_Store`)

---

### 🛠️ setup_dev.sh
**Development environment setup** - Sets up complete dev environment

```bash
./scripts/setup_dev.sh
```

**What it does:**
1. Checks Python version
2. Verifies virtual environment
3. Upgrades pip
4. Installs package in editable mode
5. Installs development dependencies:
   - Testing tools (pytest, pytest-cov)
   - Code quality (black, flake8, pylint)
   - Type checking (mypy)
   - Documentation (sphinx)
   - Build tools (build, twine)
6. Checks system dependencies (ffmpeg, Ollama)
7. Creates project directories
8. Sets up git hooks (if git repo)

**Requirements:**
- Virtual environment must be activated
- Python 3.8+

---

### 🧪 test.sh
**Test runner** - Runs tests with various options

```bash
./scripts/test.sh [OPTIONS]
```

**Options:**
- `-c, --coverage` - Run with coverage report
- `-v, --verbose` - Verbose output
- `-t, --test FILE` - Run specific test file
- `-h, --help` - Show help

**Examples:**
```bash
# Run all tests
./scripts/test.sh

# Run with coverage
./scripts/test.sh --coverage

# Run specific test
./scripts/test.sh --test tests/test_import.py

# Verbose mode
./scripts/test.sh -v
```

**Coverage report:** Generated in `htmlcov/index.html`

---

### 📦 install.sh
**User installation script** - Easy installation for end users

```bash
./scripts/install.sh
```

**What it does:**
1. Checks Python and pip
2. Checks/warns about virtual environment
3. Installs package and dependencies
4. Verifies installation
5. Checks system dependencies (Ollama, ffmpeg)
6. Shows quick start guide

**Use case:** First-time installation or clean reinstall

---

### 📦 build_distribution.sh
**Build distribution packages** - Creates wheel and source distributions

```bash
./scripts/build_distribution.sh
```

**Output:** Distribution files in `dist/`
- `interview_reporter-1.0.0-py3-none-any.whl` (wheel)
- `interview_reporter-1.0.0.tar.gz` (source)

---

### 🚀 build_executable.sh
**Build standalone executable** - Creates PyInstaller executable (if configured)

```bash
./scripts/build_executable.sh
```

---

## Quick Reference

| Task | Command |
|------|---------|
| First-time setup | `./scripts/setup_dev.sh` |
| Install package | `./scripts/install.sh` |
| Full build | `./scripts/build.sh` |
| Clean artifacts | `./scripts/clean.sh` |
| Run tests | `./scripts/test.sh` |
| Build distribution | `./scripts/build_distribution.sh` |

## Typical Workflow

### For Developers:

1. **Setup** (first time):
   ```bash
   source venv/bin/activate
   ./scripts/setup_dev.sh
   ```

2. **Development cycle**:
   ```bash
   # Make changes...
   
   # Test
   ./scripts/test.sh --coverage
   
   # Format code
   black interview_reporter/
   
   # Build
   ./scripts/build.sh
   ```

3. **Clean and rebuild**:
   ```bash
   ./scripts/clean.sh
   ./scripts/build.sh
   ```

### For Release:

1. **Prepare release**:
   ```bash
   ./scripts/clean.sh
   ./scripts/build.sh
   ```

2. **Upload to PyPI**:
   ```bash
   twine upload dist/*
   ```

## Prerequisites

- **Required:**
  - Python 3.8+
  - pip
  - Virtual environment (recommended)

- **Optional:**
  - Ollama (for LLM features)
  - ffmpeg (for video processing)
  - Git (for version control)

## Environment Variables

None required for basic operation. The scripts detect the virtual environment automatically.

## Troubleshooting

### Virtual environment not found
```bash
python3 -m venv venv
source venv/bin/activate
```

### Permission denied
```bash
chmod +x scripts/*.sh
```

### Build fails
```bash
./scripts/clean.sh
./scripts/build.sh --skip-tests
```

### Tests fail
```bash
./scripts/test.sh -v  # See detailed output
```

## Notes

- All scripts should be run from the project root
- Scripts automatically detect and use the active virtual environment
- Build artifacts are created in `dist/` directory
- Test coverage reports are in `htmlcov/` directory

## Contributing

When adding new scripts:
1. Follow the naming convention: `verb.sh`
2. Add error handling (`set -e`)
3. Include colored output for better UX
4. Add help text with `--help` option
5. Document in this README
