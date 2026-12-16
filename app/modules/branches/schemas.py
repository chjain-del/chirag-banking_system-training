
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

@model_validator(mode="after")
def validate_patch_fields(self):

    if not self.model_fields_set:
        raise ValueError("At least one field is required")

    nullable_fields = {"phone"}

    for field in self.model_fields_set:
        if getattr(self, field) is None and field not in nullable_fields:
            raise ValueError(f"{field} cannot be null")

    return self


class BranchCreate(BaseModel):

    bank_id: int = Field(gt=0)
    name: str = Field(min_length=3, max_length=150)
    branch_code: str = Field(min_length=2, max_length=30)
    ifsc_code: str = Field(
        min_length=11,
        max_length=11,
        pattern=r"^[A-Z]{4}0[A-Z0-9]{6}$"
    )
    address: str = Field(min_length=5)
    city: str = Field(min_length=2, max_length=100)
    state: str = Field(min_length=2, max_length=100)
    postal_code: str = Field(min_length=4, max_length=10)
    country: str = Field(default="India", max_length=100)
    phone: str | None = Field(default=None, max_length=20)


class BranchUpdate(BaseModel):

    name: str = Field(min_length=3, max_length=150)
    branch_code: str = Field(min_length=2, max_length=30)
    ifsc_code: str = Field(
        min_length=11,
        max_length=11,
        pattern=r"^[A-Z]{4}0[A-Z0-9]{6}$"
    )
    address: str = Field(min_length=5)
    city: str = Field(min_length=2, max_length=100)
    state: str = Field(min_length=2, max_length=100)
    postal_code: str = Field(min_length=4, max_length=10)
    country: str = Field(max_length=100)
    phone: str | None


class BranchPatch(BaseModel):

    name: str | None = Field(default=None, min_length=3, max_length=150)
    branch_code: str | None = Field(default=None, min_length=2, max_length=30)
    ifsc_code: str | None = Field(
        default=None,
        min_length=11,
        max_length=11,
        pattern=r"^[A-Z]{4}0[A-Z0-9]{6}$"
    )
    address: str | None = Field(default=None, min_length=5)
    city: str | None = Field(default=None, min_length=2, max_length=100)
    state: str | None = Field(default=None, min_length=2, max_length=100)
    postal_code: str | None = Field(default=None, min_length=4, max_length=10)
    country: str | None = Field(default=None, max_length=100)
    phone: str | None = None
    is_active: bool | None = None

    @model_validator(mode="after")
    def validate_patch_fields(self):

        if not self.model_fields_set:
            raise ValueError("At least one field is required")

        return self


class BranchOut(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    bank_id: int
    name: str
    branch_code: str
    ifsc_code: str
    address: str
    city: str
    state: str
    postal_code: str
    country: str
    phone: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime
