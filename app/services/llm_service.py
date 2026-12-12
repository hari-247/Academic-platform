from __future__ import annotations

import os

from strands import Agent
from strands.models.ollama import OllamaModel


def build_ollama_agent(system_prompt: str) -> Agent:
    model = OllamaModel(
        host=os.getenv("OLLAMA_HOST", "http://localhost:11434"),
        model_id=os.getenv("OLLAMA_MODEL_ID", "llama3.2:3b"),
    )
    return Agent(model=model, system_prompt=system_prompt)
