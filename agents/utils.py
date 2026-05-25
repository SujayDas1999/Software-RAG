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
        api_key=os.environ.get('OPENAI_KEY')
    )

def get_model():
    model = OpenAIChatModel(
        model_name='gpt-4o-mini',
        provider=_get_provider()
    )

    return model

