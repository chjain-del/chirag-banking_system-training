from fastapi import APIRouter, HTTPException, Response

from app.modules.accounts.schema import (
    AccountCreate,
    AccountReplace,
    AccountUpdate,
    AccountResponse
)

router = APIRouter()


# Temporary in-memory data
accounts = [
    {
        "account_id": 101,
        "customer_name": "Rahul",
        "account_type": "savings",
        "balance": 50000.0,
        "address": None
    },
    {
        "account_id": 102,
        "customer_name": "Amit",
        "account_type": "current",
        "balance": 100000.0,
        "address": None
    },
    {
        "account_id": 103,
        "customer_name": "Priya",
        "account_type": "savings",
        "balance": 75000.0,
        "address": None
    }
]


# Helper function
def find_account(account_id: int):
    for account in accounts:
        if account["account_id"] == account_id:
            return account

    raise HTTPException(
        status_code=404,
        detail=f"Account with ID {account_id} not found"
    )


# 1. GET: All accounts
@router.get("/", response_model=list[AccountResponse])
def get_accounts(response: Response):

    response.headers["X-Bank-Name"] = "My Banking System"

    return accounts


# Search accounts by account type
@router.get("/search", response_model=list[AccountResponse])
def search_accounts(account_type: str | None = None):

    if account_type is None:
        return accounts

    result = [
        account for account in accounts
        if account["account_type"] == account_type
    ]

    return result

# 2. GET: Account by ID
@router.get("/{account_id}", response_model=AccountResponse)
def get_account(account_id: int):

    return find_account(account_id)


# 3. POST: Create account
@router.post("/", response_model=AccountResponse, status_code=201)
def create_account(account: AccountCreate):

    new_account = {
        "account_id": max(
            (item["account_id"] for item in accounts),
            default=100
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


# 4. PUT: Complete account update
@router.put("/{account_id}", response_model=AccountResponse)
def replace_account(
    account_id: int,
    updated_account: AccountReplace
):

    account = find_account(account_id)

    account["customer_name"] = updated_account.customer_name
    account["account_type"] = updated_account.account_type
    account["balance"] = updated_account.balance
    account["address"] = (
        updated_account.address.model_dump()
        if updated_account.address else None
    )

    return account


# 5. PATCH: Partial account update
@router.patch("/{account_id}", response_model=AccountResponse)
def update_account(
    account_id: int,
    updated_account: AccountUpdate
):

    account = find_account(account_id)

    update_data = updated_account.model_dump(exclude_unset=True)

    for key, value in update_data.items():

        if key == "address" and value is not None:
            value = updated_account.address.model_dump()

        account[key] = value

    return account


# 6. DELETE: Delete account
@router.delete("/{account_id}", status_code=204)
def delete_account(account_id: int):

    account = find_account(account_id)

    accounts.remove(account)

    return Response(status_code=204)