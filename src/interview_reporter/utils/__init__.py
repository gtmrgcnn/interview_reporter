"""
Utility modules for interview-reporter.

This package contains utility classes and helpers:
- Config: Configuration management
- OllamaClient: LLM client for Ollama integration
"""

from .config import Config
from .ollama_client import OllamaClient

__all__ = ['Config', 'OllamaClient']
