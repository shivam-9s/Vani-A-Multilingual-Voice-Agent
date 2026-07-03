"""
==========================================================
REQUEST MODELS
==========================================================
"""

from pydantic import BaseModel, Field


class TextRequest(BaseModel):
    text: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="User input text"
    )