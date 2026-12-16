
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AccountCreate(BaseModel):
    bank_id: int = Field(gt=0)
    branch_id: int = Field(gt=0)
    account_type: Literal["savings", "current"]


class AccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    account_number: str
    user_id: int
    bank_id: int
    branch_id: int
    account_type: str
    balance: Decimal
    currency: str
    status: str
    created_at: datetime
    updated_at: datetime

class AccountBalanceOut(BaseModel):
    account_id: int
    account_number: str
    balance: Decimal
    currency: str
    status: str    
