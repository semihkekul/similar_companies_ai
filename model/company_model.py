
from pydantic import BaseModel, Field

class Temp():
    pass

class CompanyModel(BaseModel):
    id: int
    name: str
    description: str | None = Field(default=None, nullable=True)
    industries: list[str] | None = Field(default=None, nullable=True)
    specialities: list[str] | None = Field(default=None, nullable=True)
    size: int | None= Field(default=None, nullable=True)
