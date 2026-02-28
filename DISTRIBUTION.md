# Interview Reporter - Distribution Package

This is a complete, production-ready Python application for automated interview report generation.

## Package Contents

```
interview-reporter/
├── interview_reporter/              # Main Python package
│   ├── __init__.py                 # Package initialization
│   ├── __main__.py                 # CLI entry point
│   ├── cli.py                      # Command-line interface
│   ├── config.py                   # Configuration management
│   ├── transcribe.py               # Whisper-based transcription
│   ├── speaker_diarization.py      # Speaker identification
│   ├── json_generator.py           # Candidate profile generation
│   ├── report_generator.py         # PDF report creation
│   └── ollama_client.py            # Ollama LLM client
├── tests/                          # Unit tests (optional)
├── setup.py                        # Package installer
├── requirements.txt                # Python dependencies
├── MANIFEST.in                     # Distribution manifest
├── config.yaml                     # Example configuration
├── README.md                       # Main documentation
├── QUICKSTART.md                   # Quick start guide
├── INSTALLATION.md                 # Installation & distribution guide
├── build_distribution.sh           # Build script for wheel/source
├── build_executable.sh             # Build script for standalone exe
├── LICENSE                         # MIT License
├── .gitignore                      # Git ignore rules
└── .github/workflows/              # CI/CD workflows (optional)
    ├── tests.yml                   # Automated testing
    └── release.yml                 # Automated releases
```

## Distribution Formats

### 1. Python Wheel (.whl) - Recommended

**Advantages:**
- Fast installation
- Works on any Python 3.8+ environment
- Standard Python distribution format

**Build & Distribute:**
```bash
# Build
./build_distribution.sh

# Output: dist/interview_reporter-1.0.0-py3-none-any.whl

# Install
pip install interview_reporter-1.0.0-py3-none-any.whl
```

**Size:** ~2-3 MB  
**Users:** Python users, teams with pip  
**Share:** Email, PyPI, GitHub Releases

### 2. Source Distribution (.tar.gz)

**Advantages:**
- Platform independent
- Source code included
- Supports custom installation

**Build & Distribute:**
```bash
./build_distribution.sh

# Output: dist/interview-reporter-1.0.0.tar.gz

# Install
pip install interview-reporter-1.0.0.tar.gz
```

**Size:** ~1-2 MB  
**Users:** Developers, customization needs  
**Share:** PyPI, GitHub Releases

### 3. Standalone Executable

**Advantages:**
- No Python installation needed
- Desktop users friendly
- Single file to download

**Build & Distribute:**
```bash
./build_executable.sh

# Output: dist/interview-reporter (Linux/macOS) or interview-reporter.exe (Windows)

# Use
./dist/interview-reporter --help
```

**Size:** ~120-150 MB (includes Python + dependencies)  
**Users:** Non-technical users, Windows users  
**Share:** Website download, GitHub Releases

### 4. Docker Container

**Advantages:**
- Consistent environment
- All dependencies included
- Production-ready

**Build & Distribute:**
```bash
docker build -t interview-reporter:1.0.0 .

docker push myregistry/interview-reporter:1.0.0
```

**Size:** ~1.5-2 GB (image)  
**Users:** DevOps, cloud deployments  
**Share:** Docker Hub, private registry

### 5. PyPI Package (Python Package Index)

**Advantages:**
- Official Python package registry
- `pip install interview-reporter`
- Automatic dependency resolution

**Publish:**
```bash
pip install twine
twine upload dist/*
```

**Share:** PyPI.org  
**Access:** Global Python community

### 6. GitHub Releases

**Advantages:**
- Versioned releases
- Automatic changelog
- Multiple format options

**Create Release:**
```bash
git tag -a v1.0.0 -m "Release 1.0.0"
git push origin v1.0.0

# GitHub Actions automatically builds and uploads:
# - Wheel file
# - Source distribution
# - Windows executable
# - macOS executable
# - Linux executable

# Release appears at: github.com/yourname/interview-reporter/releases/tag/v1.0.0
```

## Distribution Recommendation Matrix

| Distribution Format | For Whom | Difficulty | Setup Time |
|---|---|---|---|
| **Wheel (.whl)** | Python users, teams | Easy | 2 minutes |
| **Source (.tar.gz)** | Developers | Easy | 5 minutes |
| **Standalone Exe** | Non-technical users | Medium | 10 minutes |
| **Docker** | DevOps, cloud | Medium | 15 minutes |
| **PyPI** | Global community | Easy | 5 minutes |
| **GitHub Releases** | GitHub users | Easy | 1 minute |

## Quick Start: Create Your First Distribution

### For Teams (Internal Use)

```bash
# 1. Build wheel
./build_distribution.sh

# 2. Share the wheel file
cp dist/interview_reporter-1.0.0-py3-none-any.whl ~/shared/

# 3. Users install with
pip install ~/shared/interview_reporter-1.0.0-py3-none-any.whl
```

### For Web Download (Desktop Users)

```bash
# 1. Build executable
./build_executable.sh

# 2. Create download page
# Upload dist/interview-reporter or interview-reporter.exe to your website

# 3. Users download and run
./interview-reporter --help
```

### For Python Community (PyPI)

```bash
# 1. Create PyPI account at pypi.org

# 2. Build distributions
./build_distribution.sh

# 3. Upload
pip install twine
twine upload dist/*

# 4. Users install with
pip install interview-reporter
```

### For Git Releases (GitHub/GitLab)

```bash
# 1. Push code
git add .
git commit -m "Release v1.0.0"
git push

# 2. Tag release
git tag -a v1.0.0

# 3. Create release on GitHub
# - Attach wheel file
# - Attach executable
# - Write release notes

# 4. Users access via
https://github.com/yourname/interview-reporter/releases

# Or install with
pip install git+https://github.com/yourname/interview-reporter.git
```

## Version Management

Update version for new releases:

**File 1: interview_reporter/__init__.py**
```python
__version__ = "1.0.0"
```

**File 2: setup.py**
```python
setup(
    version='1.0.0',
    ...
)
```

**Tag in Git:**
```bash
git tag -a v1.0.0 -m "Release version 1.0.0"
git push origin v1.0.0
```

## Distribution Checklist

Before distributing, verify:

- [ ] All tests pass: `pytest tests/`
- [ ] CLI works: `interview-reporter check`
- [ ] Example workflow complete
- [ ] Version updated in `__init__.py` and `setup.py`
- [ ] CHANGELOG.md updated
- [ ] README.md reviewed
- [ ] No API keys or secrets in code
- [ ] Dependencies listed in `requirements.txt`
- [ ] Build succeeds: `./build_distribution.sh`
- [ ] Installation verified in clean environment

## Installation Instructions for Users

### Wheel File Installation

```bash
pip install interview_reporter-1.0.0-py3-none-any.whl
interview-reporter --version
```

### Source Distribution Installation

```bash
tar -xzf interview-reporter-1.0.0.tar.gz
cd interview-reporter-1.0.0
pip install -e .
interview-reporter --version
```

### Standalone Executable

```bash
# Download interview-reporter (or interview-reporter.exe on Windows)
chmod +x interview-reporter  # macOS/Linux
./interview-reporter --help
```

### Docker Container

```bash
docker pull myregistry/interview-reporter:1.0.0
docker run myregistry/interview-reporter:1.0.0 workflow --help
```

### PyPI Installation

```bash
pip install interview-reporter
interview-reporter --version
```

### From GitHub

```bash
git clone https://github.com/yourname/interview-reporter.git
cd interview-reporter
pip install -e .
interview-reporter --version
```

## Support & Maintenance

### User Support Channels

1. **GitHub Issues** - Bug reports and feature requests
2. **GitHub Discussions** - Q&A and general help
3. **Email** - Enterprise support (contact@example.com)
4. **Documentation** - README.md, QUICKSTART.md, INSTALLATION.md

### Collecting User Feedback

Request feedback through:
- GitHub issues template
- Anonymous survey (Google Forms)
- Email feedback
- Usage analytics (optional)

### Handling Updates

```bash
# Users can update with
pip install --upgrade interview-reporter

# Or with wheel
pip install --upgrade interview_reporter-1.1.0-py3-none-any.whl
```

## License & Credits

**License:** MIT (included in LICENSE file)

**Attribution:**
- Whisper: OpenAI speech recognition
- Ollama: Local LLM inference
- ReportLab: PDF generation
- Click: CLI framework

See [LICENSE](LICENSE) for full details.

---

**Version:** 1.0.0  
**Last Updated:** February 2026  
**Status:** Production Ready ✓
