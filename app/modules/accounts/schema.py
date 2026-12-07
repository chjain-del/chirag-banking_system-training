from pydantic import BaseModel, Field
from typing import Literal


class Address(BaseModel):
    city: str = Field(min_length=2)
    state: str = Field(min_length=2)
    pincode: str = Field(min_length=6, max_length=6)


# POST: Create account
class AccountCreate(BaseModel):
    customer_name: str = Field(min_length=2, max_length=50)
    account_type: Literal["savings", "current"]
    balance: float = Field(default=0.0, ge=0)
    address: Address | None = None


# PUT: Complete account replacement
class AccountReplace(BaseModel):
    customer_name: str = Field(min_length=2, max_length=50)
    account_type: Literal["savings", "current"]
    balance: float = Field(ge=0)
    address: Address | None


# PATCH: Partial account update
class AccountUpdate(BaseModel):
    customer_name: str | None = Field(
        default=None, min_length=2, max_length=50
    )
    account_type: Literal["savings", "current"] | None = None
    balance: float | None = Field(default=None, ge=0)
    address: Address | None = None


# API response
class AccountResponse(BaseModel):
    account_id: int
    customer_name: str
    account_type: str
    balance: float
    address: Address | None = None