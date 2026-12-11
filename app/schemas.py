"""Pydantic model that checks the data sent to the API."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Book(BaseModel):
    # Removes extra spaces, so a title of "   " counts as empty.
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200)
    author: str = Field(min_length=1, max_length=200)
    genre: str = Field(default="", max_length=60)
    year: int | None = Field(default=None, ge=1, le=2100)
    status: Literal["to_read", "reading", "finished"] = "to_read"
    rating: int | None = Field(default=None, ge=1, le=5)
    review: str = Field(default="", max_length=5000)
