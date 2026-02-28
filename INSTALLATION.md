# Installation & Distribution Guide

## Table of Contents
- [Installation Methods](#installation-methods)
- [System Requirements](#system-requirements)
- [Creating Distributions](#creating-distributions)
- [Deployment Options](#deployment-options)
- [Troubleshooting](#troubleshooting)

## Installation Methods

### Method 1: Direct Installation from Repository (Recommended for Development)

```bash
# Clone/Navigate to the repo
cd interview-reporter

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e .

# Verify installation
interview-reporter --version
```

### Method 2: Install from Distribution Package

```bash
# Using wheel file
pip install interview_reporter-1.0.0-py3-none-any.whl

# Or from source distribution
pip install interview-reporter-1.0.0.tar.gz
```

### Method 3: Using conda/mamba

```bash
# Create conda environment
conda create -n interview-reporter python=3.11
conda activate interview-reporter

# Install from local directory
cd interview-reporter
pip install -e .
```

### Method 4: Install from PyPI (When Published)

```bash
pip install interview-reporter
```

## System Requirements

### Minimal Requirements
- **OS**: Linux, macOS, or Windows
- **Python**: 3.8 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **Disk Space**: 5GB (includes Whisper models)

### Required Software
- **Ollama**: For AI-powered analysis
  ```bash
  # Install from https://ollama.com
  # Then pull the model:
  ollama pull llama3.2
  ```
  
- **FFmpeg**: For audio processing
  ```bash
  # Ubuntu/Debian
  sudo apt-get install ffmpeg
  
  # macOS
  brew install ffmpeg
  
  # Windows
  # Download from https://ffmpeg.org/download.html
  ```

### Python Dependencies (auto-installed)
- `click` - CLI framework
- `requests` - HTTP client
- `reportlab` - PDF generation
- `openai-whisper` - Audio transcription
- `pyyaml` - Configuration
- `pdfminer.six` - PDF text extraction
- `python-docx` - DOCX file handling

## Creating Distributions

### 1. Build Wheel Distribution

```bash
cd interview-reporter

# Install build tools
pip install build

# Build wheel and source distribution
python -m build

# Output files in dist/
ls dist/
```

### 2. Build Standalone Executable

```bash
# Install PyInstaller
pip install pyinstaller

# Create executable
cd interview-reporter
pyinstaller --onefile \
  --name interview-reporter \
  --add-data "./interview_reporter:interview_reporter" \
  interview_reporter/__main__.py

# Executable in dist/interview-reporter
./dist/interview-reporter --help
```

### 3. Create Docker Image

```dockerfile
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Install Ollama (optional in Docker)
# Instructions: https://hub.docker.com/r/ollama/ollama

# Copy application
WORKDIR /app
COPY interview-reporter /app/

# Install Python package
RUN pip install -e .

# Set entrypoint
ENTRYPOINT ["interview-reporter"]
```

Build and run:
```bash
docker build -t interview-reporter:1.0.0 .
docker run -p 11434:11434 interview-reporter:1.0.0 workflow --help
```

## Deployment Options

### Option 1: pip Package Distribution

**Best for**: Teams using Python/pip

```bash
# Build
python -m build

# Share wheel file
# Users install with:
pip install interview_reporter-1.0.0-py3-none-any.whl
```

**Distribution Package Contents:**
```
interview_reporter-1.0.0-py3-none-any.whl  (2-3 MB)
```

### Option 2: Standalone Executable

**Best for**: Non-technical users, Windows users without Python

```bash
# Build executable
pyinstaller --onefile interview_reporter/__main__.py

# Share executable
./dist/interview-reporter
```

**Distribution Package Contents:**
```
interview-reporter-1.0.0-windows.exe (100-150 MB)
interview-reporter-1.0.0-linux (100-150 MB)
interview-reporter-1.0.0-macos (100-150 MB)
```

### Option 3: Docker Container

**Best for**: Production deployments, consistency across environments

```bash
# Build image
docker build -t interview-reporter:1.0.0 .

# Share via Docker Hub
docker tag interview-reporter:1.0.0 myusername/interview-reporter:1.0.0
docker push myusername/interview-reporter:1.0.0
```

**Distribution Package Contents:**
```
Dockerfile
docker-compose.yml (optional)
requirements.txt
```

### Option 4: Git Repository

**Best for**: Teams, open-source distribution

```bash
# Create GitHub/GitLab repository
# Users clone and install:
git clone https://github.com/yourusername/interview-reporter.git
cd interview-reporter
pip install -e .
```

## Distribution Package Checklist

Create a `DISTRIBUTION_CHECKLIST.md`:

- [ ] Code tested and working
- [ ] All dependencies listed in `requirements.txt`
- [ ] `setup.py` configured correctly
- [ ] Version bumped in `__init__.py` and `setup.py`
- [ ] Distribution built: `python -m build`
- [ ] Install verified: `pip install dist/*.whl`
- [ ] CLI works: `interview-reporter --help`
- [ ] Test workflow runs successfully
- [ ] README.md and docs updated
- [ ] CHANGELOG.md created
- [ ] License included (LICENSE file)
- [ ] Gitignored setup: `.gitignore` configured

## Quick Release Steps

```bash
# 1. Update version
# Edit: interview_reporter/__init__.py, setup.py
__version__ = "1.0.1"

# 2. Run tests
pytest tests/

# 3. Build distributions
python -m build

# 4. Test installation
python -m venv test_env
source test_env/bin/activate
pip install dist/interview_reporter-1.0.1-py3-none-any.whl
interview-reporter check
deactivate

# 5. Tag release
git tag -a v1.0.1 -m "Release version 1.0.1"
git push origin v1.0.1

# 6. Upload to PyPI
twine upload dist/interview_reporter-1.0.1*
```

## Troubleshooting

### "command not found: interview-reporter"

```bash
# Ensure installation is in active environment
source /path/to/venv/bin/activate
pip install -e .

# Or use full path
/path/to/venv/bin/interview-reporter --help
```

### "Module not found" or "ImportError"

```bash
# Reinstall with dependencies
pip install --no-cache-dir -e .

# Or upgrade specific packages
pip install --upgrade click requests reportlab
```

### Ollama connection failed

```bash
# Check if Ollama is running
ollama list

# Start Ollama service
ollama serve

# Or use different host
interview-reporter check --ollama-host http://your-server:11434
```

### Whisper model download fails

```bash
# Pre-download model
python -c "import whisper; whisper.load_model('base')"

# Or specify model location
WHISPER_CACHE=/path/to/models interview-reporter transcribe --model base
```

### FFmpeg not found

```bash
# Linux
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg

# Windows - Add to PATH or use full path
set FFMPEG_PATH=C:\path\to\ffmpeg.exe
```

## Documentation

### Required Documentation Files

1. **README.md** - Main documentation
2. **INSTALLATION.md** - Installation guide (this file)
3. **QUICKSTART.md** - Quick start guide
4. **API.md** - Python API documentation
5. **CHANGELOG.md** - Version history
6. **CONTRIBUTING.md** - Contribution guidelines
7. **LICENSE** - MIT License

### Generate Documentation

```bash
# Using sphinx (optional)
pip install sphinx
sphinx-quickstart docs/
sphinx-build -b html docs/ docs/_build/

# Or just markdown documentation
# Commit docs/ to repository
```

## Support & Help

- **GitHub Issues**: Report bugs
- **GitHub Discussions**: Ask questions
- **Documentation**: See README.md and docs/
- **Email**: support@example.com

---

**Version**: 1.0.0  
**Last Updated**: February 2026  
**Maintainer**: Interview Reporter Team
