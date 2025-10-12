"""Ollama AI integration service."""

import requests
import json
from typing import Optional
from models.student import Student


class OllamaService:
    """Service for Ollama AI integration."""
    
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "llama3"):
        self.base_url = base_url
        self.model = model
    
    def generate_student_summary(self, student: Student) -> tuple[Optional[str], Optional[str]]:
        """Generate AI summary for a student."""
        try:
            # Prepare prompt for Ollama
            prompt = self._create_prompt(student)
            
            # Make request to Ollama
            url = f"{self.base_url}/api/generate"
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": True
            }
            
            response = requests.post(url, json=payload, stream=True, timeout=30)
            response.raise_for_status()
            
            # Collect streaming response
            summary_parts = []
            for line in response.iter_lines():
                if line:
                    try:
                        chunk = json.loads(line.decode('utf-8'))
                        if 'response' in chunk:
                            summary_parts.append(chunk['response'])
                    except json.JSONDecodeError:
                        continue
            
            summary = ''.join(summary_parts).strip()
            
            if not summary:
                return None, "Failed to generate summary"
            
            return summary, None
        
        except requests.exceptions.ConnectionError:
            return None, "Cannot connect to Ollama. Make sure Ollama is running on localhost:11434"
        except requests.exceptions.Timeout:
            return None, "Ollama request timed out"
        except requests.exceptions.RequestException as e:
            return None, f"Ollama request failed: {str(e)}"
        except Exception as e:
            return None, "Failed to generate summary"
    
    def _create_prompt(self, student: Student) -> str:
        """Create prompt for Ollama."""
        return f"Summarize the following student profile: Name: {student.name}, Age: {student.age}, Email: {student.email}"
    
    def is_available(self) -> bool:
        """Check if Ollama service is available."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False


# Global service instance
ollama_service = OllamaService()
