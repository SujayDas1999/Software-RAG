from pydantic import BaseModel, Field

class FaissSearchRequest(BaseModel):
    prompt: str = Field(..., description="A prompt field which will be used by user to send request")