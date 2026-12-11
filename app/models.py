from pydantic import BaseModel, Field, field_validator
from typing import Literal

class Requirements(BaseModel):
    width: float = Field(30, ge=20, le=120, description='Plot width in feet')
    depth: float = Field(50, ge=25, le=160)
    location: str = Field('Rishikesh', min_length=1, max_length=100)
    bedrooms: int = Field(2, ge=1, le=4)
    bathrooms: int = Field(1, ge=1, le=3)
    floors: Literal[1] = 1
    parking: bool = False
    budget: float = Field(3000000, gt=0, le=1e9)
    rate: float = Field(1800, gt=0, le=100000)
    draft_setback: float = Field(1, ge=0, le=10)
    mode: Literal['family','budget'] = 'family'
    @field_validator('location')
    @classmethod
    def clean_location(cls, v):
        if not v.strip(): raise ValueError('Location cannot be blank')
        return v.strip()

class Prompt(BaseModel):
    text: str = Field(min_length=1, max_length=2000)

class AssistantRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
    previous: dict[str, str | int | float | bool | None] = Field(default_factory=dict, max_length=11)
