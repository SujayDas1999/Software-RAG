from pydantic import BaseModel, Field


class Todo(BaseModel):
    user_id: int = Field(..., description="User Id associated with a todo")
    id: int = Field(..., description="Unique identifier of a todo")
    title: str = Field(..., description="Title of a todo")
    completed: bool = Field(..., description="Field which states whether a todo is completed or not")