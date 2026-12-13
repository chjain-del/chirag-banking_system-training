from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProfileCreate(BaseModel):

    date_of_birth: date | None = None

    gender: str | None = Field(
        default=None,
        pattern=r"^(male|female|other)$"
    )

    address: str | None = Field(
        default=None,
        min_length=5,
        max_length=500
    )

    city: str | None = Field(
        default=None,
        max_length=100
    )

    state: str | None = Field(
        default=None,
        max_length=100
    )

    postal_code: str | None = Field(
        default=None,
        min_length=4,
        max_length=10
    )

    country: str | None = Field(
        default=None,
        max_length=100
    )

from pydantic import model_validator


class ProfileUpdate(BaseModel):
    # PUT: saare fields dena zaroori hai.
    # Nullable fields ko null bhi bhej sakte ho.

    date_of_birth: date | None
    gender: str | None = Field(
        pattern=r"^(male|female|other)$"
    )
    address: str | None = Field(
        min_length=5,
        max_length=500
    )
    city: str | None = Field(max_length=100)
    state: str | None = Field(max_length=100)
    postal_code: str | None = Field(
        min_length=4,
        max_length=10
    )
    country: str | None = Field(max_length=100)


class ProfilePatch(BaseModel):
    # PATCH: saare fields optional hain.

    date_of_birth: date | None = None
    gender: str | None = Field(
        default=None,
        pattern=r"^(male|female|other)$"
    )
    address: str | None = Field(
        default=None,
        min_length=5,
        max_length=500
    )
    city: str | None = Field(default=None, max_length=100)
    state: str | None = Field(default=None, max_length=100)
    postal_code: str | None = Field(
        default=None,
        min_length=4,
        max_length=10
    )
    country: str | None = Field(default=None, max_length=100)

    @model_validator(mode="after")
    def validate_patch_fields(self):
        if not self.model_fields_set:
            raise ValueError("At least one field is required")

        return self

class ProfileOut(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    date_of_birth: date | None
    gender: str | None
    address: str | None
    city: str | None
    state: str | None
    postal_code: str | None
    country: str | None
    created_at: datetime
    updated_at: datetime