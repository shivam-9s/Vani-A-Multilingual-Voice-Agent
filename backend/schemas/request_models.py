"""
==========================================================
REQUEST MODELS
==========================================================
"""

from pydantic import BaseModel, Field, ConfigDict


class TextRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    text: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="User input text"
    )
