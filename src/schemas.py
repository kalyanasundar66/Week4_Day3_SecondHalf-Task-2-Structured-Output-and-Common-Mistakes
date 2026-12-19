from pydantic import BaseModel, Field


class ResumeOutput(BaseModel):
    """Expected structure for extracted resume information."""

    name: str
    skills: list[str]
    years_experience: int = Field(ge=0)


class ResumeOutputWithConfidence(ResumeOutput):
    """Resume output with an additional confidence score."""

    confidence: float = Field(ge=0.0, le=1.0)
