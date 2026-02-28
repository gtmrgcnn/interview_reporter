"""
Interview Reporter - Automated Interview Report Generation System

A complete end-to-end solution for generating professional interview evaluation 
reports from video recordings using AI-powered analysis with Ollama and Whisper.
"""

__version__ = "1.0.0"
__author__ = "Interview Reporter Team"
__license__ = "MIT"

from .utils.config import Config
from .utils.ollama_client import OllamaClient
from .transcribe import TranscriptExtractor
from .speaker_diarization import SpeakerDiarization
from .json_generator import CandidateJSONGenerator
from .report_generator import ReportGenerator

__all__ = [
    "Config",
    "OllamaClient",
    "TranscriptExtractor",
    "SpeakerDiarization",
    "CandidateJSONGenerator",
    "ReportGenerator",
]
