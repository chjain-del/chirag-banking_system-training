
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


# Bank Create Schema
class BankCreate(BaseModel):

    name: str = Field(min_length=3, max_length=150)
    code: str = Field(min_length=2, max_length=20)
    description: str | None = None
    headquarters: str | None = Field(default=None, max_length=200)


# Bank PUT Update Schema
class BankUpdate(BaseModel):

    name: str = Field(min_length=3, max_length=150)
    code: str = Field(min_length=2, max_length=20)
    description: str | None
    headquarters: str | None


# Bank PATCH Schema
class BankPatch(BaseModel):

    name: str | None = Field(default=None, min_length=3, max_length=150)
    code: str | None = Field(default=None, min_length=2, max_length=20)
    description: str | None = None
    headquarters: str | None = Field(default=None, max_length=200)

    @model_validator(mode="after")
    def validate_patch_fields(self):

        if not self.model_fields_set:
            raise ValueError("At least one field is required")

        return self


# Bank Response Schema
class BankOut(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    code: str
    description: str | None
    headquarters: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime
