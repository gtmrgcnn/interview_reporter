"""Transcript extraction from video files using Whisper."""

import os
from pathlib import Path
from typing import Optional, List, Dict
import whisper


class TranscriptExtractor:
    """Extract transcripts from video/audio files using Whisper (OpenAI)."""

    SUPPORTED_FORMATS = (
        '.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv',
        '.wav', '.mp3', '.m4a', '.flac', '.aac', '.ogg'
    )

    def __init__(self, model: str = "base", device: str = "cuda", output_dir: str = "transcripts"):
        """
        Initialize transcript extractor with Whisper.
        
        Args:
            model: Whisper model size (tiny, base, small, medium, large)
                  - tiny: Fastest, least accurate (~75 MB)
                  - base: Fast & balanced (default) (~140 MB)
                  - small: Better accuracy (~461 MB)
                  - medium: High accuracy (~1.5 GB)
                  - large: Highest accuracy (~2.9 GB)
            device: Device to use (cpu, cuda) - defaults to cuda for GPU acceleration
            output_dir: Directory to save transcripts
        """
        self.model_name = model
        self.device = device
        self.output_dir = output_dir
        self.model = None
        
        os.makedirs(output_dir, exist_ok=True)
        print(f"📁 Output directory: {os.path.abspath(output_dir)}")

    def load_model(self):
        """Load Whisper model (done once, cached for reuse)."""
        if self.model is None:
            print(f"🤖 Loading Whisper model: {self.model_name}")
            self.model = whisper.load_model(self.model_name, device=self.device)
            print("✓ Model loaded successfully")

    def extract(self, video_path: str) -> Optional[str]:
        """
        Extract transcript from single video/audio file using Whisper.
        
        Args:
            video_path: Path to video/audio file
            
        Returns:
            Extracted transcript text or None if failed
        """
        if not os.path.exists(video_path):
            print(f"❌ File not found: {video_path}")
            return None

        self.load_model()
        
        try:
            file_size_mb = os.path.getsize(video_path) / (1024 * 1024)
            print(f"🎥 Transcribing: {os.path.basename(video_path)} ({file_size_mb:.1f} MB)")
            
            result = self.model.transcribe(video_path)
            transcript = result["text"].strip()
            
            print(f"✓ Transcription completed ({len(transcript)} characters)")
            return transcript
        except Exception as e:
            print(f"❌ Error transcribing {video_path}: {e}")
            return None

    def save_transcript(self, transcript: str, output_path: str):
        """
        Save transcript to file.
        
        Args:
            transcript: Transcript text
            output_path: Path to save transcript
        """
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(transcript)
        print(f"✓ Saved: {output_path}")

    def extract_from_directory(self, directory: str) -> Dict[str, str]:
        """
        Extract transcripts from all video files in a directory.
        
        Searches recursively for video files and extracts transcripts.
        Supports both flat directory and candidate folder structure.
        
        Args:
            directory: Directory containing video files (or candidate subdirectories)
            
        Returns:
            Dictionary of {filename: transcript}
        """
        transcripts = {}
        video_files = []
        
        # Check if directory has subdirectories (candidate folders)
        subdirs = [d for d in Path(directory).iterdir() if d.is_dir()]
        
        if subdirs:
            print(f"🔍 Found {len(subdirs)} candidate folder(s)")
            # Search in subdirectories (candidate folders)
            for subdir in subdirs:
                print(f"\n📂 Searching: {subdir.name}")
                for ext in self.SUPPORTED_FORMATS:
                    video_files.extend(subdir.glob(f"*{ext}"))
                    video_files.extend(subdir.glob(f"*{ext.upper()}"))
        else:
            print(f"🔍 Searching for video files in: {directory}")
            # Search directly in provided directory
            for ext in self.SUPPORTED_FORMATS:
                video_files.extend(Path(directory).glob(f"*{ext}"))
                video_files.extend(Path(directory).glob(f"*{ext.upper()}"))
        
        if not video_files:
            print(f"⚠️  No video files found in {directory}")
            print(f"   Supported formats: {', '.join(self.SUPPORTED_FORMATS)}")
            return transcripts
        
        print(f"Found {len(video_files)} video file(s) to process\n")
        
        # Process each video file
        for idx, video_file in enumerate(video_files, 1):
            print(f"[{idx}/{len(video_files)}] Processing: {video_file.name}")
            print("-" * 60)
            
            transcript = self.extract(str(video_file))
            
            if transcript:
                # Store transcript in memory
                transcripts[video_file.name] = transcript
                
                # Save to output directory with cleaned filename
                output_filename = video_file.stem.replace(' ', '_').lower() + ".txt"
                output_path = os.path.join(self.output_dir, output_filename)
                self.save_transcript(transcript, output_path)
                print()
            else:
                print(f"⚠️  Skipped: {video_file.name}\n")
        
        # Print summary
        print("=" * 60)
        print(f"✅ TRANSCRIPTION COMPLETE")
        print("=" * 60)
        print(f"Total processed: {len(transcripts)}/{len(video_files)}")
        print(f"Saved to: {os.path.abspath(self.output_dir)}")
        
        return transcripts

    def extract_candidates(self, base_directory: str, candidate_names: List[str]) -> Dict[str, str]:
        """
        Extract transcripts from specific candidates.
        
        Useful when you have named candidate folders.
        
        Args:
            base_directory: Base directory containing candidate folders
            candidate_names: List of candidate folder names
            
        Returns:
            Dictionary of {candidate_name: transcript}
        """
        transcripts = {}
        
        for candidate in candidate_names:
            candidate_dir = os.path.join(base_directory, candidate)
            
            if not os.path.exists(candidate_dir):
                print(f"⚠️  Candidate directory not found: {candidate_dir}")
                continue
            
            print(f"\n{'='*60}")
            print(f"Processing: {candidate}")
            print(f"{'='*60}")
            
            # Find video file in this candidate directory
            video_file = None
            for ext in self.SUPPORTED_FORMATS:
                files = list(Path(candidate_dir).glob(f"*{ext}"))
                if files:
                    video_file = files[0]
                    break
            
            if not video_file:
                print(f"⚠️  No video file found in {candidate_dir}")
                continue
            
            # Extract transcript
            transcript = self.extract(str(video_file))
            
            if transcript:
                transcripts[candidate] = transcript
                
                # Save with candidate name
                output_filename = candidate.replace(' ', '_').lower() + ".txt"
                output_path = os.path.join(self.output_dir, output_filename)
                self.save_transcript(transcript, output_path)
        
        print(f"\n{'='*60}")
        print(f"✅ Successfully extracted {len(transcripts)}/{len(candidate_names)} transcripts")
        print(f"{'='*60}")
        
        return transcripts

    def __repr__(self) -> str:
        return f"TranscriptExtractor(model={self.model_name}, device={self.device}, output_dir={self.output_dir})"

