"""Shapes of the data we expect from Gemini."""
from typing import List

from pydantic import BaseModel, Field


class ApplicantEvaluation(BaseModel):

    name: str

    photography_interest: int = Field(ge=0, le=25)
    creativity: int = Field(ge=0, le=25)
    motivation: int = Field(ge=0, le=25)
    teamwork: int = Field(ge=0, le=25)

    strengths: List[str]
    improvements: List[str]
    recommendation: str
