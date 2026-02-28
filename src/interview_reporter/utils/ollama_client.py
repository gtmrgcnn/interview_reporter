"""Ollama LLM client for AI-powered analysis."""

import json
import requests
from typing import Optional, Dict, Any, List
import time


class OllamaClient:
    """Client for interacting with Ollama LLM service."""

    def __init__(self, host: str = "http://localhost:11434", model: str = "llama3.2", timeout: int = 300):
        """
        Initialize Ollama client.
        
        Args:
            host: Ollama server host URL
            model: Model name to use
            timeout: Request timeout in seconds
        """
        self.host = host
        self.model = model
        self.timeout = timeout
        self.base_url = f"{host}/api"

    def check_connection(self) -> bool:
        """Check if Ollama service is running."""
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=10)
            return response.status_code == 200
        except Exception as e:
            print(f"Error connecting to Ollama: {e}")
            return False

    def check_model(self) -> bool:
        """Check if the specified model is available."""
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=10)
            if response.status_code == 200:
                models = response.json().get("models", [])
                model_names = [m.get("name", "").split(":")[0] for m in models]
                return self.model.split(":")[0] in model_names
        except Exception as e:
            print(f"Error checking model: {e}")
        return False

    def generate(self, prompt: str, stream: bool = False) -> str:
        """
        Generate response from Ollama.
        
        Args:
            prompt: Input prompt
            stream: Whether to stream response
            
        Returns:
            Generated text
        """
        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": stream,
            }
            
            if stream:
                return self._stream_generate(payload)
            else:
                response = requests.post(
                    f"{self.base_url}/generate",
                    json=payload,
                    timeout=self.timeout
                )
                response.raise_for_status()
                return response.json().get("response", "")
        except Exception as e:
            print(f"Error generating with Ollama: {e}")
            return ""

    def _stream_generate(self, payload: Dict) -> str:
        """Generate response with streaming."""
        accumulated = ""
        try:
            response = requests.post(
                f"{self.base_url}/generate",
                json=payload,
                timeout=self.timeout,
                stream=True
            )
            response.raise_for_status()
            
            for line in response.iter_lines():
                if line:
                    data = json.loads(line)
                    accumulated += data.get("response", "")
                    if data.get("done", False):
                        break
        except Exception as e:
            print(f"Error in streaming: {e}")
        
        return accumulated

    def parse_json(self, prompt: str) -> Optional[Dict[str, Any]]:
        """
        Generate and parse JSON response from Ollama.
        
        Args:
            prompt: Prompt requesting JSON output
            
        Returns:
            Parsed JSON dictionary or None
        """
        response = self.generate(prompt)
        
        # Try to extract JSON from response
        try:
            # Look for JSON block
            import re
            match = re.search(r'\{.*\}', response, re.DOTALL)
            if match:
                json_str = match.group()
                return json.loads(json_str)
        except (json.JSONDecodeError, AttributeError) as e:
            print(f"Error parsing JSON: {e}")
        
        return None

    def embedding(self, text: str) -> Optional[List[float]]:
        """
        Generate embedding for text.
        
        Args:
            text: Input text
            
        Returns:
            Embedding vector or None
        """
        try:
            payload = {
                "model": self.model,
                "prompt": text,
            }
            response = requests.post(
                f"{self.base_url}/embeddings",
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json().get("embedding")
        except Exception as e:
            print(f"Error generating embedding: {e}")
            return None

    def pull_model(self, model_name: str) -> bool:
        """
        Pull/download a model.
        
        Args:
            model_name: Model name to pull
            
        Returns:
            True if successful
        """
        try:
            payload = {"name": model_name}
            response = requests.post(
                f"{self.base_url}/pull",
                json=payload,
                timeout=600  # Long timeout for download
            )
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"Error pulling model: {e}")
            return False

    def __repr__(self) -> str:
        return f"OllamaClient(host={self.host}, model={self.model})"
