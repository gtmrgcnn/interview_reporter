"""Speaker diarization using Ollama LLM for interview transcript analysis."""

import os
import re
from typing import List, Dict, Tuple, Optional
from .utils.ollama_client import OllamaClient


class SpeakerDiarization:
    """Identify and label speakers (Interviewer vs Candidate) in transcripts."""

    def __init__(self, ollama_client: Optional[OllamaClient] = None):
        """
        Initialize speaker diarization.
        
        Args:
            ollama_client: OllamaClient instance
        """
        self.ollama_client = ollama_client or OllamaClient()

    def identify_speakers_pattern(self, transcript: str) -> List[Dict[str, str]]:
        """
        Identify speakers using pattern matching (fast method).
        
        Assumes:
        - Interviewer asks questions (ends with ?)
        - Questions are typically shorter than answers
        - Candidate gives longer answers
        """
        segments = []
        
        # Split by common sentence endings and question marks
        import re
        # Split on ?, ., or when we see clear question patterns
        sentences = re.split(r'(?<=[.?])\s+(?=[A-Z])', transcript)
        
        current_speaker = None
        current_text = ""
        current_is_question = False
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            # Determine if this is a question
            is_question = sentence.rstrip().endswith('?') or \
                          self._looks_like_question(sentence)
            
            # If speaker likely changed
            if current_speaker and is_question != current_is_question:
                if current_text:
                    segments.append({
                        "speaker": current_speaker,
                        "text": current_text.strip(),
                        "is_question": current_is_question
                    })
                current_text = sentence
                current_speaker = "Interviewer" if is_question else "Candidate"
                current_is_question = is_question
            else:
                if current_text:
                    current_text += " " + sentence
                else:
                    current_text = sentence
                    current_speaker = "Interviewer" if is_question else "Candidate"
                    current_is_question = is_question
        
        # Add final segment
        if current_text:
            segments.append({
                "speaker": current_speaker,
                "text": current_text.strip(),
                "is_question": current_is_question
            })
        
        # Filter very short segments as noise
        segments = [s for s in segments if len(s["text"]) > 10]
        
        return segments

    def _looks_like_question(self, text: str) -> bool:
        """Check if text looks like a question."""
        if not text:
            return False
        
        text = text.strip()
        question_starts = [
            'what', 'how', 'why', 'when', 'where', 'who', 'which',
            'can ', 'could ', 'would ', 'should ', 'do ', 'does ',
            'have ', 'has ', 'will ', 'is ', 'are ', 'am ',
            'tell ', 'explain ', 'describe ', 'share '
        ]
        
        text_lower = text.lower()
        
        # Check for question mark
        if text.endswith('?'):
            return True
        
        # Check for question starts
        for start in question_starts:
            if text_lower.startswith(start):
                return True
        
        # Questions often have shorter length
        words = len(text.split())
        if words < 20 and any(word in text_lower for word in question_starts):
            return True
        
        return False

    def identify_speakers_llm(self, transcript: str) -> List[Dict[str, str]]:
        """
        Identify speakers using Ollama LLM (more accurate).
        
        Args:
            transcript: Interview transcript
            
        Returns:
            List of speaker segments with labels
        """
        # Check connection
        if not self.ollama_client.check_connection():
            print("Warning: Ollama not available. Using pattern-based identification.")
            return self.identify_speakers_pattern(transcript)

        prompt = f"""Analyze this interview transcript and identify who is speaking (Interviewer or Candidate).

Rules:
- INTERVIEWER: Usually asks questions, gives instructions, conducts the interview
- CANDIDATE: Answers questions, provides information about themselves

For each distinct speaker turn, provide JSON output with this structure:
{{"speaker": "Interviewer" or "Candidate", "text": "exact text from transcript"}}

Provide one JSON object per line for each speaker segment.

TRANSCRIPT:
{transcript[:4000]}  # Limit to first 4000 chars for speed

OUTPUT (JSON lines format):"""

        try:
            response = self.ollama_client.generate(prompt)
            segments = []
            
            # Parse JSON lines output
            for line in response.split('\n'):
                line = line.strip()
                if not line:
                    continue
                try:
                    import json
                    segment = json.loads(line)
                    if "speaker" in segment and "text" in segment:
                        segments.append(segment)
                except:
                    pass
            
            if segments:
                return segments
        except Exception as e:
            print(f"Error in LLM-based diarization: {e}")
        
        # Fallback to pattern-based
        return self.identify_speakers_pattern(transcript)

    def diarize(self, transcript: str, method: str = "llm") -> List[Dict[str, str]]:
        """
        Diarize transcript (identify speakers).
        
        Args:
            transcript: Interview transcript
            method: Method to use ('llm' or 'pattern')
            
        Returns:
            List of speaker segments
        """
        if method == "llm":
            return self.identify_speakers_llm(transcript)
        else:
            return self.identify_speakers_pattern(transcript)

    def format_labeled_transcript(self, segments: List[Dict[str, str]]) -> str:
        """
        Format diarized segments as labeled transcript.
        
        Args:
            segments: Speaker segments
            
        Returns:
            Formatted transcript with speaker labels
        """
        output = []
        for segment in segments:
            speaker = segment.get("speaker", "Unknown")
            text = segment.get("text", "")
            output.append(f"[{speaker}]: {text}\n")
        
        return "\n".join(output)

    def save_diarized_transcript(self, segments: List[Dict[str, str]], output_path: str):
        """
        Save diarized transcript to file.
        
        Args:
            segments: Speaker segments
            output_path: Path to save file
        """
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(self.format_labeled_transcript(segments))
        
        print(f"✓ Diarized transcript saved: {output_path}")

    def extract_q_and_a(self, segments: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """
        Extract Q&A pairs from diarized segments.
        
        Args:
            segments: Speaker segments
            
        Returns:
            List of Q&A pairs
        """
        qa_pairs = []
        i = 0
        
        while i < len(segments) - 1:
            current = segments[i]
            next_seg = segments[i + 1]
            
            # Look for Interviewer question followed by Candidate answer
            if (current.get("speaker") == "Interviewer" and 
                next_seg.get("speaker") == "Candidate"):
                qa_pairs.append({
                    "question": current.get("text", ""),
                    "answer": next_seg.get("text", "")
                })
                i += 2
            else:
                i += 1
        
        return qa_pairs

    def __repr__(self) -> str:
        return f"SpeakerDiarization(ollama_client={self.ollama_client})"
