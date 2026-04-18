from enum import Enum
import os
from typing import Literal
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider
from dotenv import load_dotenv
from pydantic import BaseModel, ConfigDict, Field

load_dotenv()

def _get_provider():
    return OpenAIProvider(
        base_url='http://localhost:11434/v1',
        api_key="ollama"
    )

def get_model():
    model = OpenAIChatModel(
        "gemma3:1b",
        provider=_get_provider()
    )

    return model

