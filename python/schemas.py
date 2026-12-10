
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class LeadCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    business: str = Field(min_length=2, max_length=150)

    budget: float = Field(gt=0, le=1000000)

    requirement: str = Field(
        min_length=10,
        max_length=2000
    )


class LeadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    business: str
    budget: float
    requirement: str
    ai_analysis: str | None = None
    buying_intent: str | None = None
    lead_score: int
    lead_status: str
    follow_up_message: str | None = None
    created_at: str | None = None
