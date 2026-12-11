"""Pluggable LLM. Default = Ollama (free, local). Set LLM_PROVIDER=anthropic to use Claude."""
import os

import requests


def generate(prompt: str) -> str:
    if os.getenv("LLM_PROVIDER", "ollama") == "anthropic":
        import anthropic
        msg = anthropic.Anthropic().messages.create(
            model=os.getenv("ANTHROPIC_MODEL", "claude-haiku-5-5"),
            max_tokens=1200,
            messages=[{"role": "user", "content": prompt}],
        )
        return msg.content[0].text
    r = requests.post(
        "http://localhost:11434/api/generate",
        json={"model": os.getenv("OLLAMA_MODEL", "llama3.2"), "prompt": prompt, "stream": False},
        timeout=300,
    )
    r.raise_for_status()
    return r.json()["response"]
