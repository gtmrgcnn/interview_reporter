"""Command-line interface for Interview Reporter."""

import os
import sys
from pathlib import Path
from typing import Optional
import click

from . import __version__
from .utils.config import Config
from .transcribe import TranscriptExtractor
from .speaker_diarization import SpeakerDiarization
from .json_generator import CandidateJSONGenerator
from .report_generator import ReportGenerator
from .utils.ollama_client import OllamaClient


@click.group()
@click.version_option(version=__version__)
def cli():
    """Interview Reporter - Automated Interview Report Generation System"""
    pass


@cli.command()
@click.option('--input', type=click.Path(exists=True), required=True,
              help='Input directory with video files')
@click.option('--output', type=click.Path(), default='transcripts',
              help='Output directory for transcripts')
@click.option('--model', type=click.Choice(['tiny', 'base', 'small', 'medium', 'large']),
              default='base', help='Whisper model size')
@click.option('--device', type=click.Choice(['cpu', 'cuda']), default='cpu',
              help='Device to use for transcription')
def transcribe(input: str, output: str, model: str, device: str):
    """Extract audio transcripts from video files using Whisper."""
    click.echo(f"🎥 Extracting transcripts from {input}...")
    click.echo(f"   Model: {model}, Device: {device}")
    
    extractor = TranscriptExtractor(model=model, device=device, output_dir=output)
    transcripts = extractor.extract_from_directory(input)
    
    click.echo(f"✓ Extracted {len(transcripts)} transcript(s)")


@cli.command()
@click.option('--input', type=click.Path(exists=True), required=True,
              help='Directory with transcript files')
@click.option('--output', type=click.Path(), default='transcripts_diarized',
              help='Output directory for diarized transcripts')
@click.option('--method', type=click.Choice(['llm', 'pattern']), default='llm',
              help='Diarization method')
@click.option('--ollama-host', default='http://localhost:11434',
              help='Ollama server host')
@click.option('--ollama-model', default='llama3.2',
              help='Ollama model to use')
def diarize(input: str, output: str, method: str, ollama_host: str, ollama_model: str):
    """Identify speakers (Interviewer/Candidate) in transcripts."""
    click.echo(f"🔊 Identifying speakers in {input}...")
    
    ollama = OllamaClient(host=ollama_host, model=ollama_model)
    
    if not ollama.check_connection():
        click.echo("⚠️  Warning: Cannot connect to Ollama. Using pattern-based method.")
        method = "pattern"
    
    diarizer = SpeakerDiarization(ollama)
    
    transcript_files = Path(input).glob("*.txt")
    count = 0
    
    for transcript_file in transcript_files:
        with open(transcript_file, 'r', encoding='utf-8') as f:
            transcript = f.read()
        
        segments = diarizer.diarize(transcript, method=method)
        
        output_filename = transcript_file.stem + "_diarized.txt"
        output_path = os.path.join(output, output_filename)
        diarizer.save_diarized_transcript(segments, output_path)
        count += 1
    
    click.echo(f"✓ Diarized {count} transcript(s)")


@cli.command()
@click.option('--transcripts', type=click.Path(exists=True), required=True,
              help='Directory with transcript files')
@click.option('--resumes', type=click.Path(exists=True), required=True,
              help='Directory with resume files')
@click.option('--jd', type=click.Path(exists=True), required=True,
              help='Job description file path')
@click.option('--output', type=click.Path(), default='candidate_jsons',
              help='Output directory for JSON files')
@click.option('--method', type=click.Choice(['llm', 'fallback']), default='llm',
              help='Generation method')
@click.option('--ollama-host', default='http://localhost:11434',
              help='Ollama server host')
@click.option('--ollama-model', default='llama3.2',
              help='Ollama model to use')
def analyze(transcripts: str, resumes: str, jd: str, output: str, method: str,
            ollama_host: str, ollama_model: str):
    """Generate structured candidate JSON from interview data."""
    click.echo(f"🧠 Analyzing interviews...")
    click.echo(f"   Transcripts: {transcripts}")
    click.echo(f"   Resumes: {resumes}")
    click.echo(f"   JD: {jd}")
    
    ollama = OllamaClient(host=ollama_host, model=ollama_model)
    generator = CandidateJSONGenerator(ollama)
    
    os.makedirs(output, exist_ok=True)
    
    # Get list of transcript files
    transcript_files = list(Path(transcripts).glob("*.txt"))
    
    if not transcript_files:
        click.echo("⚠️  No transcript files found")
        return
    
    for transcript_file in transcript_files:
        # Extract candidate name from filename
        candidate_name = transcript_file.stem.replace('_', ' ').title()
        
        with open(transcript_file, 'r', encoding='utf-8') as f:
            transcript = f.read()
        
        # Find resume for this candidate
        resume_files = list(Path(resumes).glob(f"*{transcript_file.stem}*"))
        resume_path = str(resume_files[0]) if resume_files else ""
        
        if not resume_path:
            click.echo(f"⚠️  No resume found for {candidate_name}")
            continue
        
        click.echo(f"  Processing: {candidate_name}...")
        candidate_data = generator.generate(candidate_name, transcript, resume_path, jd, method=method)
        
        output_filename = f"{transcript_file.stem}_candidate.json"
        output_path = os.path.join(output, output_filename)
        generator.save_json(candidate_data, output_path)
    
    click.echo(f"✓ Generated candidate JSON files")


@cli.command()
@click.option('--input', type=click.Path(exists=True), required=False,
              help='Directory containing candidate folders with JSON files')
@click.option('--json', type=click.Path(exists=True), required=False,
              help='Specific JSON file to process')
@click.option('--output', type=click.Path(), default='reports',
              help='Output directory for PDF reports')
@click.option('--template', type=click.Choice(['professional', 'detailed']),
              default='professional', help='Report template')
def report(input: str, json: str, output: str, template: str):
    """Generate PDF reports from candidate JSON files."""
    click.echo(f"📄 Generating PDF reports...")
    
    generator = ReportGenerator(template=template)
    
    os.makedirs(output, exist_ok=True)
    
    if json:
        # Process single file
        click.echo(f"  Processing: {json}")
        generator.generate_from_file(json, os.path.join(output, "report.pdf"))
    elif input:
        # Process all JSON files in directory tree
        generator.batch_generate(input, output)
    else:
        click.echo("❌ Provide either --input or --json")
        return
    
    click.echo(f"✓ Reports saved to {output}")


@cli.command()
@click.option('--input', type=click.Path(exists=True), required=True,
              help='Input directory with candidate folders (containing resumes)')
@click.option('--videos', type=click.Path(exists=True), 
              help='Directory with MP4/video files (optional, for transcription)')
@click.option('--transcripts', type=click.Path(exists=True),
              help='Directory with pre-made transcripts (skips transcription if provided)')
@click.option('--jd', type=click.Path(exists=True), required=True,
              help='Job description file path')
@click.option('--output', type=click.Path(), default='reports',
              help='Output directory for reports')
@click.option('--skip-transcribe', is_flag=True,
              help='Skip transcription (use existing transcripts)')
@click.option('--skip-diarize', is_flag=True,
              help='Skip speaker identification')
@click.option('--parallel', is_flag=True,
              help='Process candidates in parallel')
@click.option('--template', type=click.Choice(['professional', 'detailed']),
              default='professional', help='Report template')
@click.option('--model', type=click.Choice(['tiny', 'base', 'small', 'medium', 'large']),
              default='base', help='Whisper model for transcription')
@click.option('--ollama-host', default='http://localhost:11434',
              help='Ollama server host')
@click.option('--ollama-model', default='llama3.2',
              help='Ollama model to use')
def workflow(input: str, videos: str, transcripts: str, jd: str, output: str, 
             skip_transcribe: bool, skip_diarize: bool, parallel: bool, template: str,
             model: str, ollama_host: str, ollama_model: str):
    """Run complete end-to-end interview processing workflow (MP4 → PDF)."""
    click.echo("=" * 70)
    click.echo("🎬 Interview Reporter - Complete Workflow (MP4 → PDF)")
    click.echo("=" * 70)
    click.echo()
    
    # Setup directories
    if transcripts:
        # User provided pre-made transcripts
        transcripts_dir = transcripts
    else:
        # We'll create transcripts
        transcripts_dir = os.path.join(output, "transcripts")
    
    resumes_dir = input
    json_dir = os.path.join(output, "candidate_jsons")
    
    # Step 1: Transcription
    if not skip_transcribe and not transcripts:
        click.echo("[STEP 1/5] 🎥 Transcribing MP4 videos to text...")
        if videos:
            # User specified videos directory
            click.echo(f"   Source: {videos}")
            ctx = click.Context(transcribe)
            ctx.params = {
                'input': videos,
                'output': transcripts_dir,
                'model': model,
                'device': 'cpu'
            }
            transcribe.invoke(ctx)
        else:
            # Look for video files in candidate folders
            click.echo(f"   Searching for videos in: {input}")
            video_found = False
            for candidate_folder in Path(input).iterdir():
                if candidate_folder.is_dir():
                    # Look for video files
                    video_files = list(candidate_folder.glob("*.mp4")) + \
                                 list(candidate_folder.glob("*.avi")) + \
                                 list(candidate_folder.glob("*.mov"))
                    if video_files:
                        video_found = True
                        click.echo(f"   Found {len(video_files)} video(s) in {candidate_folder.name}")
                        ctx = click.Context(transcribe)
                        ctx.params = {
                            'input': str(candidate_folder),
                            'output': transcripts_dir,
                            'model': model,
                            'device': 'cpu'
                        }
                        transcribe.invoke(ctx)
            if not video_found:
                click.echo("   ⚠️  No video files found. Skipping transcription.")
                click.echo("   💡 Tip: Use --videos to specify video directory")
                click.echo("   💡 Or use --transcripts to provide pre-made transcript files")
    else:
        if skip_transcribe:
            click.echo("[STEP 1/5] ⏭️  Skipping transcription (--skip-transcribe)")
        elif transcripts:
            click.echo(f"[STEP 1/5] ✓ Using provided transcripts: {transcripts}")
    
    click.echo()
    
    # Step 2: Speaker Diarization
    if not skip_diarize:
        click.echo("[STEP 2/5] 👥 Identifying speakers (Candidate vs Interviewer)...")
        ctx = click.Context(diarize)
        ctx.params = {
            'input': transcripts_dir,
            'output': transcripts_dir,
            'method': 'pattern',  # Use fast method in workflow
            'ollama_host': ollama_host,
            'ollama_model': ollama_model
        }
        diarize.invoke(ctx)
    else:
        click.echo("[STEP 2/5] ⏭️  Skipping speaker identification")
    
    click.echo()
    
    # Step 3: Analysis
    click.echo("[STEP 3/5] 🧠 Analyzing interviews & extracting skills (LLM-Enhanced)...")
    ctx = click.Context(analyze)
    ctx.params = {
        'transcripts': transcripts_dir,
        'resumes': resumes_dir,
        'jd': jd,
        'output': json_dir,
        'method': 'fallback',  # Uses LLM with fallback
        'ollama_host': ollama_host,
        'ollama_model': ollama_model
    }
    analyze.invoke(ctx)
    
    click.echo()
    
    # Step 4: Recommendation Generation (Enhanced)
    click.echo("[STEP 4/5] 🤖 Generating intelligent recommendations...")
    click.echo("   Using LLM-based multi-dimensional analysis")
    
    click.echo()
    
    # Step 5: Report Generation
    click.echo("[STEP 5/5] 📄 Generating professional PDF reports...")
    ctx = click.Context(report)
    ctx.params = {
        'input': json_dir,
        'json': None,
        'output': output,
        'template': template
    }
    report.invoke(ctx)
    
    click.echo()
    click.echo("=" * 70)
    click.echo("✅ WORKFLOW COMPLETE!")
    click.echo("=" * 70)
    click.echo(f"\n📊 Reports saved to: {output}")
    
    # List reports
    report_dir = Path(output)
    if report_dir.exists():
        pdf_files = list(report_dir.glob("*.pdf"))
        if pdf_files:
            click.echo(f"\n📋 Generated Reports ({len(pdf_files)}):")
            for pdf in pdf_files:
                size_kb = pdf.stat().st_size / 1024
                click.echo(f"   ✓ {pdf.name} ({size_kb:.1f} KB)")
    
    click.echo("\n🎯 Workflow Summary:")
    click.echo(f"   Input:       {input}")
    if videos:
        click.echo(f"   Videos:      {videos}")
    click.echo(f"   JD:          {jd}")
    click.echo(f"   Transcripts: {transcripts_dir}")
    click.echo(f"   Output:      {output}")
    click.echo(f"   Template:    {template}")
    click.echo(f"   Model:       {ollama_model} (Ollama)")
    click.echo()



@cli.command()
def check():
    """Check system requirements and Ollama connection."""
    click.echo("=" * 60)
    click.echo("System Requirements Check")
    click.echo("=" * 60)
    click.echo()
    
    # Check Python
    click.echo(f"✓ Python {sys.version.split()[0]}")
    
    # Check required packages
    packages = ['whisper', 'reportlab', 'requests', 'click']
    for package in packages:
        try:
            __import__(package)
            click.echo(f"✓ {package}")
        except ImportError:
            click.echo(f"✗ {package} - NOT INSTALLED")
    
    click.echo()
    
    # Check Ollama
    click.echo("Checking Ollama...")
    ollama = OllamaClient()
    
    if ollama.check_connection():
        click.echo("✓ Ollama is running")
        
        if ollama.check_model():
            click.echo(f"✓ Model '{ollama.model}' is available")
        else:
            click.echo(f"⚠️  Model '{ollama.model}' not found")
            click.echo(f"   Run: ollama pull {ollama.model}")
    else:
        click.echo("✗ Ollama not running")
        click.echo("  Start Ollama with: ollama serve")
    
    click.echo()
    click.echo("=" * 60)


if __name__ == '__main__':
    cli()
