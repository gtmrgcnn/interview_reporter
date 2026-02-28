# Interview Reporter

**Automated Interview Report Generation System**

A complete end-to-end solution for generating professional interview evaluation reports from video recordings using AI-powered analysis.

## Features

✨ **Complete Automation**
- Extract transcripts from interview videos (MP4, MP3, etc.)
- AI-powered speaker identification (Interviewer vs Candidate)
- Intelligent analysis of candidate responses
- Match skills against job descriptions
- Generate professional PDF reports

🤖 **Powered by Local AI**
- Uses Ollama (llama3.2) for local, private analysis
- No API keys needed
- Fast Whisper-based transcription
- Works completely offline

📊 **Professional Reports**
- Structured JSON candidate profiles
- Beautiful PDF reports via ReportLab
- Skills assessment and gap analysis
- Data-driven recommendations

## Installation

### Prerequisites

1. **Ollama** (for AI analysis)
   ```bash
   curl -fsSL https://ollama.com/install.sh | sh
   ollama pull llama3.2
   ```

2. **Python 3.8+**

### Install Interview Reporter

```bash
pip install -e .
```

Or install from the package directory:
```bash
cd interview-reporter
pip install -e .
```

## Quick Start

### 1. Setup Your Project Structure

```
my_interviews/
├── job_descriptions/
│   └── job_description.txt
├── candidates/
│   ├── John Doe/
│   │   ├── interview.mp4        # Video file
│   │   └── resume.txt           # Resume (txt, pdf, or docx)
│   └── Jane Smith/
│       ├── interview.mp4
│       └── resume.pdf
```

### 2. Run Complete Workflow

```bash
# From your interviews directory
interview-reporter workflow --input .

# Or specify paths explicitly
interview-reporter workflow \
  --input ./candidates \
  --jd ./job_descriptions/jd.txt \
  --output ./reports
```

### 3. Individual Commands

```bash
# Step 1: Extract transcripts from videos
interview-reporter transcribe --input ./candidates

# Step 2: Identify speakers in transcripts
interview-reporter diarize --input ./transcripts

# Step 3: Generate candidate JSON files
interview-reporter analyze \
  --transcripts ./transcripts \
  --resumes ./candidates \
  --jd ./job_descriptions/jd.txt

# Step 4: Generate PDF reports
interview-reporter report --input ./candidates --output ./reports
```

## Usage Examples

### Process Single Candidate

```bash
interview-reporter workflow \
  --candidate "Pratyay Amrit" \
  --video "./Pratyay Amrit/interview.mp4" \
  --resume "./resumes/pratyay_amrit.txt" \
  --jd "./JD.txt" \
  --output "./reports"
```

### Batch Process All Candidates

```bash
interview-reporter workflow --input . --parallel
```

### Generate Report from Existing JSON

```bash
interview-reporter report \
  --json "./Pratyay Amrit/pratyay_amrit_candidate.json" \
  --output "./reports"
```

## Configuration

Create a `config.yaml` in your project directory:

```yaml
# Ollama Configuration
ollama:
  model: llama3.2
  host: http://localhost:11434
  timeout: 300

# Whisper Configuration
whisper:
  model: base  # tiny, base, small, medium, large
  device: cpu  # cpu or cuda

# Report Configuration
reports:
  format: pdf  # pdf, json, or both
  template: professional  # professional or detailed
  
# Processing
processing:
  parallel: false
  max_workers: 4
```

## CLI Commands Reference

### `workflow`
Run complete end-to-end workflow
```bash
interview-reporter workflow [OPTIONS]
```

**Options:**
- `--input PATH`: Input directory with candidate folders
- `--jd PATH`: Job description file path
- `--output PATH`: Output directory for reports
- `--candidate NAME`: Process single candidate only
- `--parallel`: Process multiple candidates in parallel
- `--skip-transcribe`: Skip transcription (use existing transcripts)
- `--skip-diarize`: Skip speaker identification

### `transcribe`
Extract audio transcripts from video files
```bash
interview-reporter transcribe --input PATH [OPTIONS]
```

**Options:**
- `--model {tiny,base,small,medium,large}`: Whisper model size
- `--output PATH`: Output directory for transcripts

### `diarize`
Identify speakers in transcripts (Interviewer/Candidate)
```bash
interview-reporter diarize --input PATH [OPTIONS]
```

**Options:**
- `--output PATH`: Output directory for labeled transcripts
- `--method {llm,pattern}`: Diarization method

### `analyze`
Generate structured candidate JSON from interview data
```bash
interview-reporter analyze [OPTIONS]
```

**Options:**
- `--transcripts PATH`: Transcripts directory
- `--resumes PATH`: Resumes directory
- `--jd PATH`: Job description file
- `--output PATH`: Output directory for JSON files

### `report`
Generate PDF reports from candidate JSON
```bash
interview-reporter report --input PATH [OPTIONS]
```

**Options:**
- `--json PATH`: Specific JSON file to process
- `--output PATH`: Output directory for PDF reports
- `--template {professional,detailed}`: Report template

## Project Structure

```
interview-reporter/
├── interview_reporter/          # Main package
│   ├── __init__.py
│   ├── __main__.py             # CLI entry point
│   ├── cli.py                  # Command-line interface
│   ├── config.py               # Configuration management
│   ├── transcribe.py           # Video transcription
│   ├── speaker_diarization.py  # Speaker identification
│   ├── json_generator.py       # Candidate JSON generation
│   ├── report_generator.py     # PDF report creation
│   └── ollama_client.py        # Ollama LLM client
├── setup.py                     # Package installation
├── requirements.txt             # Dependencies
└── README.md                    # Documentation
```

## Requirements

- Python 3.8+
- Ollama with llama3.2 model
- FFmpeg (for audio processing)
- See `requirements.txt` for Python dependencies

## Distribution

### As Python Package

```bash
# Build wheel
python setup.py sdist bdist_wheel

# Install from wheel
pip install dist/interview_reporter-*.whl
```

### As Standalone Executable (PyInstaller)

```bash
# Install PyInstaller
pip install pyinstaller

# Create executable
pyinstaller --onefile --name interview-reporter interview_reporter/__main__.py

# Executable will be in dist/
./dist/interview-reporter --help
```

## Troubleshooting

### Ollama Connection Issues
```bash
# Check if Ollama is running
ollama list

# Start Ollama service
ollama serve
```

### Whisper Model Issues
```bash
# Models are downloaded on first use
# Pre-download specific model:
python -c "import whisper; whisper.load_model('base')"
```

### FFmpeg Not Found
```bash
# Ubuntu/Debian
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg
```

## License

MIT License - feel free to use and distribute

## Support

For issues and questions, please open an issue on the repository.

---

**Built with ❤️ for automating interview evaluations**
