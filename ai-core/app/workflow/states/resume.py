from pydantic import BaseModel, Field
from typing import List


class ResumeReview(BaseModel):
    summary: str | None = Field(
        description="A summary of the resume", default="No CV provided"
    )
    strengths: List[str] | None = Field(
        description="A list of strengths of the resume", default=[]
    )
    weaknesses: List[str] | None = Field(
        description="A list of weaknesses of the resume", default=[]
    )
    recommendations: List[str] | None = Field(
        description="A list of brief recommendations for the resume", default=[]
    )
    score: float | None = Field(
        description="The overall score of the resume", ge=0.0, le=1.0
    )
