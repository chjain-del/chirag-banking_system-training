
# from fastapi import FastAPI

# app = FastAPI(title="Banking System API")

# # Hardcoded sample data
# accounts = [
#     {
#         "account_id": 101,
#         "customer_name": "Rahul",
#         "account_type": "savings",
#         "balance": 50000.0
#     },
#     {
#         "account_id": 102,
#         "customer_name": "Amit",
#         "account_type": "current",
#         "balance": 100000.0
#     },
#     {
#         "account_id": 103,
#         "customer_name": "Priya",
#         "account_type": "savings",
#         "balance": 75000.0
#     }
# ]


# # 1. Welcome endpoint
# @app.get("/")
# def home():
#     return {"message": "Welcome to Banking System API"}


# # 2. Get all accounts
# @app.get("/accounts")
# def get_accounts():
#     return accounts


# # 3. Get account by ID (Path Parameter)
# @app.get("/accounts/{account_id}")
# def get_account(account_id: int):
#     for account in accounts:
#         if account["account_id"] == account_id:
#             return account

#     return {"message": "Account not found"}


# # 4. Search accounts (Query Parameter)
# @app.get("/search")
# def search_accounts(account_type: str = None):
#     if account_type is None:
#         return accounts

#     result = [
#         account for account in accounts
#         if account["account_type"] == account_type
#     ]

#     return result




from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Literal


app = FastAPI(title="Banking System API")


# -------------------------------
# 1. Nested Pydantic Model
# -------------------------------

class Address(BaseModel):
    city: str = Field(min_length=2)
    state: str = Field(min_length=2)
    pincode: str = Field(min_length=6, max_length=6)


# -------------------------------
# 2. Request Model
# -------------------------------

class AccountCreate(BaseModel):
    customer_name: str = Field(min_length=2, max_length=50)
    account_type: Literal["savings", "current"]
    balance: float = Field(default=0.0, ge=0)
    address: Address | None = None


# -------------------------------
# 3. Response Model
# -------------------------------

class AccountResponse(BaseModel):
    account_id: int
    customer_name: str
    account_type: str
    balance: float
    address: Address | None = None


# -------------------------------
# 4. Hardcoded Sample Data
# -------------------------------

accounts = [
    {
        "account_id": 101,
        "customer_name": "Rahul",
        "account_type": "savings",
        "balance": 50000.0
    },
    {
        "account_id": 102,
        "customer_name": "Amit",
        "account_type": "current",
        "balance": 100000.0
    },
    {
        "account_id": 103,
        "customer_name": "Priya",
        "account_type": "savings",
        "balance": 75000.0
    }
]


# -------------------------------
# 5. Welcome Endpoint
# -------------------------------

@app.get("/")
def home():
    return {"message": "Welcome to Banking System API"}


# -------------------------------
# 6. Get All Accounts
# -------------------------------

@app.get("/accounts", response_model=list[AccountResponse])
def get_accounts():
    return accounts


# -------------------------------
# 7. Get Account By ID
# -------------------------------

@app.get("/accounts/{account_id}", response_model=AccountResponse)
def get_account(account_id: int):

    for account in accounts:
        if account["account_id"] == account_id:
            return account

    raise HTTPException(
        status_code=404,
        detail="Account not found"
    )


# -------------------------------
# 8. Search Accounts
# -------------------------------

@app.get("/search", response_model=list[AccountResponse])
def search_accounts(account_type: str | None = None):

    if account_type is None:
        return accounts

    result = [
        account for account in accounts
        if account["account_type"] == account_type
    ]

    return result


# -------------------------------
# 9. Create Account (POST)
# -------------------------------

@app.post("/accounts", response_model=AccountResponse, status_code=201)
def create_account(account: AccountCreate):

    new_account = {
        "account_id": max(
            item["account_id"] for item in accounts
        ) + 1,
        "customer_name": account.customer_name,
        "account_type": account.account_type,
        "balance": account.balance,
        "address": (
            account.address.model_dump()
            if account.address else None
        )
    }

    accounts.append(new_account)

    return new_account

