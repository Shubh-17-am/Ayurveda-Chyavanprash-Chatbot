"""
LLM Client for Groq Llama 3 70B
Optional: used only if GROQ_API_KEY is available.
"""
from typing import List, Dict, Optional
import os

try:
    from groq import Groq
except ImportError:
    Groq = None  # type: ignore


class GroqLLM:
    """Thin wrapper around Groq Llama models for chat completion."""

    def __init__(self, model: str = "llama-3.3-70b-versatile", api_key: Optional[str] = None):
        if Groq is None:
            raise ImportError("groq package is not installed. Run `pip install groq`.")

        key = api_key or os.getenv("GROQ_API_KEY")
        if not key:
            raise ValueError("GROQ_API_KEY is not set. Please set it as an environment variable or pass api_key.")

        self.client = Groq(api_key=key)
        self.model = model

    def generate(
        self,
        system_prompt: str,
        question: str,
        context: str,
    ) -> str:
        """
        Call Groq LLM to generate an answer.
        The prompt is explicitly instructed to answer only what is asked.
        """
        messages: List[Dict[str, str]] = [
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": f"Question:\n{question}\n\nContext:\n{context}\n\nAnswer only the question, in simple clear language. Do not mention price unless explicitly asked about price or cost.",
            },
        ]

        # Try the primary model, fallback to alternatives if it fails
        models_to_try = [
            self.model,
            "llama-3.1-70b-versatile",  # Fallback option
            "llama-3.1-8b-instant",     # Faster alternative
            "mixtral-8x7b-32768",       # Alternative model
        ]
        
        last_error = None
        for model_name in models_to_try:
            try:
                completion = self.client.chat.completions.create(
                    model=model_name,
                    messages=messages,
                    temperature=0.2,
                    max_tokens=512,
                )
                # Update self.model if we used a fallback
                if model_name != self.model:
                    self.model = model_name
                return (completion.choices[0].message.content or "").strip()
            except Exception as e:
                last_error = e
                # If model is decommissioned, try next one
                if "decommissioned" in str(e).lower() or "model" in str(e).lower():
                    continue
                # For other errors, raise immediately
                raise
        
        # If all models failed, raise the last error
        raise ValueError(f"All model attempts failed. Last error: {last_error}")


