from typing import Literal

from pydantic import BaseModel, Field


class IssueIn(BaseModel):
    category: Literal["garbage", "pothole", "streetlight", "drain", "other"]
    description: str = Field(min_length=5, max_length=1000)
    lat: float = Field(ge=-90, le=90)
    lng: float = Field(ge=-180, le=180)