# Quick Start Guide

Get up and running with Interview Reporter in 5 minutes!

## Prerequisites

Before starting, ensure you have installed:

1. **Ollama** (for AI analysis)
   ```bash
   # Visit https://ollama.com and follow installation instructions
   # Then pull the model:
   ollama pull llama3.2
   ```

2. **FFmpeg** (for audio processing)
   ```bash
   # Ubuntu/Debian
   sudo apt-get install ffmpeg
   
   # macOS
   brew install ffmpeg
   
   # Windows - Download from https://ffmpeg.org
   ```

## Installation

### Option A: pip (Recommended)

```bash
# Install the package
pip install -e .

# Or from wheel file
pip install interview_reporter-1.0.0-py3-none-any.whl

# Verify installation
interview-reporter --version
```

### Option B: Standalone Executable (Windows/No Python)

```bash
# Extract the downloaded executable
interview-reporter --version
```

## Your First Workflow

### Step 1: Prepare Your Data

Create a folder structure:
```
my_interviews/
├── candidates/
│   ├── John Doe/
│   │   ├── interview.mp4      (video file)
│   │   └── resume.txt         (or .pdf, .docx)
│   └── Jane Smith/
│       ├── interview.mp4
│       └── resume.pdf
├── job_descriptions/
│   └── job_description.txt
```

### Step 2: Extract Transcripts from Videos

```bash
interview-reporter transcribe \
  --input ./candidates \
  --output ./transcripts
```

This extracts audio transcripts from all MP4 files using Whisper AI.

**Output**: `transcripts/` folder with `.txt` files

### Step 3: Identify Speakers

```bash
interview-reporter diarize \
  --input ./transcripts \
  --output ./transcripts_labeled \
  --method llm
```

This identifies who is speaking (Interviewer vs Candidate).

**Output**: `transcripts_labeled/` with speaker labels

### Step 4: Generate Candidate Profiles

```bash
interview-reporter analyze \
  --transcripts ./transcripts \
  --resumes ./candidates \
  --jd ./job_descriptions/job_description.txt \
  --output ./candidate_profiles \
  --method fallback
```

This creates structured JSON profiles with skills, experience, and recommendations.

**Output**: `candidate_profiles/` with `*_candidate.json` files

### Step 5: Generate PDF Reports

```bash
interview-reporter report \
  --input ./candidate_profiles \
  --output ./reports \
  --template professional
```

This creates beautiful PDF reports for each candidate.

**Output**: `reports/` with PDF files ready to share

## One-Command Workflow

Run everything in one command:

```bash
interview-reporter workflow \
  --input ./my_interviews/candidates \
  --jd ./my_interviews/job_descriptions/job_description.txt \
  --output ./my_interviews/reports
```

## Working with Single Candidate

Process just one interview:

```bash
# Process one candidate
interview-reporter analyze \
  --transcripts ./transcripts/john_doe.txt \
  --resumes ./candidates/John\ Doe/resume.txt \
  --jd ./job_description.txt \
  --output ./profiles

# Generate report
interview-reporter report \
  --json ./profiles/john_doe_candidate.json \
  --output ./reports
```

## System Check

Before running, verify everything is set up:

```bash
interview-reporter check
```

**Expected output:**
```
✓ Python 3.11.2
✓ whisper
✓ reportlab
✓ requests
✓ click
✓ Ollama is running
✓ Model 'llama3.2' is available
```

## Working with Existing Transcripts

If you already have transcripts (skip transcription):

```bash
interview-reporter workflow \
  --input ./my_interviews/candidates \
  --jd ./job_descriptions/job_description.txt \
  --output ./reports \
  --skip-transcribe
```

## Configuration

Create a `config.yaml` in your project folder to customize:

```yaml
# Whisper Configuration
whisper:
  model: base  # Options: tiny, base, small, medium, large
  device: cpu  # Options: cpu, cuda

# Ollama Configuration
ollama:
  host: http://localhost:11434
  model: llama3.2
  timeout: 300

# Report Configuration
reports:
  template: professional  # Options: professional, detailed
  format: pdf
```

## Troubleshooting

### "Ollama not running"

```bash
# Start Ollama
ollama serve

# In another terminal, verify it's running
ollama list
```

### "FFmpeg not found"

```bash
# Install FFmpeg
# Ubuntu: sudo apt-get install ffmpeg
# macOS: brew install ffmpeg
# Windows: Download from https://ffmpeg.org
```

### "No transcripts found"

```bash
# Check transcript files exist
ls ./transcripts/

# Run transcribe command first
interview-reporter transcribe --input ./candidates --output ./transcripts
```

### "Cannot find Ollama model"

```bash
# List available models
ollama list

# Pull the model
ollama pull llama3.2
```

## Common Commands Reference

```bash
# Check everything is working
interview-reporter check

# Get help on any command
interview-reporter --help
interview-reporter workflow --help
interview-reporter analyze --help

# Extract transcripts from videos
interview-reporter transcribe --input ./videos

# Identify speakers in transcripts
interview-reporter diarize --input ./transcripts

# Generate candidate JSON files
interview-reporter analyze --transcripts ./transcripts --resumes ./candidates --jd ./jd.txt

# Generate PDF reports
interview-reporter report --input ./candidates

# Run complete workflow
interview-reporter workflow --input ./candidates --jd ./job_description.txt --output ./reports

# Process specific candidate
interview-reporter analyze --transcripts ./transcripts/john_doe.txt --resumes ./john_doe_resume.txt --jd ./jd.txt
```

## Output Files Structure

```
reports/
├── Interview_Report_John_Doe.pdf      # Professional PDF report
├── Interview_Report_Jane_Smith.pdf
├── Interview_Report_Bob_Johnson.pdf
└── ...

candidate_profiles/
├── john_doe_candidate.json            # Structured candidate data
├── jane_smith_candidate.json
└── ...

transcripts/
├── john_doe.txt                       # Raw transcripts
├── jane_smith.txt
└── ...
```

## What's in the PDF Report?

Each report includes:

- **Interview Evaluation Report** - Title page with candidate name and position
- **Executive Summary** - Overview of candidate's performance
- **Candidate Background** - Experience, contact info, position applied
- **Technical Skills Assessment** - Skills demonstrated in interview
- **Professional Experience & Projects** - Key Q&A from interview
- **Recommendation** - Final hiring recommendation
- **Confidentiality Notice** - Standard legal footer

## Next Steps

1. ✅ Install interview-reporter
2. ✅ Check system setup: `interview-reporter check`
3. ✅ Prepare your interview videos and resumes
4. ✅ Run workflow: `interview-reporter workflow --input ./data --jd ./jd.txt --output ./reports`
5. ✅ View generated PDF reports
6. 📧 Share reports with your team

## Getting Help

- Run `interview-reporter --help` for command help
- Run `interview-reporter COMMAND --help` for specific command help
- Check [README.md](README.md) for full documentation
- See [INSTALLATION.md](INSTALLATION.md) for advanced setup

---

**Ready to automate interview reporting?** 🚀

Start with: `interview-reporter check`

Then: `interview-reporter workflow --input ./candidates --jd ./job_description.txt --output ./reports`
