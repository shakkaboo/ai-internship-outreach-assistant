import os
import requests
from dotenv import load_dotenv

load_dotenv()


class LLMProvider:
    def __init__(self):
        self.provider = os.getenv("LLM_PROVIDER", "ollama")

        if self.provider == "ollama":
            self.model_name = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
            self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

        elif self.provider == "gemini":
            from google import genai

            api_key = os.getenv("GEMINI_API_KEY")

            if not api_key:
                raise ValueError("GEMINI_API_KEY is missing in .env file")

            self.model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
            self.client = genai.Client(api_key=api_key)

        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")

    def generate_text(self, prompt):
        if self.provider == "ollama":
            return self._generate_with_ollama(prompt)

        if self.provider == "gemini":
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )
            return response.text

        raise ValueError(f"Unsupported LLM provider: {self.provider}")

    def _generate_with_ollama(self, prompt):
        url = f"{self.base_url}/api/generate"

        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0.1,
                "num_ctx": 4096
            }
        }

        response = requests.post(url, json=payload, timeout=180)

        if response.status_code != 200:
            raise RuntimeError(f"Ollama error: {response.text}")

        data = response.json()
        return data.get("response", "")