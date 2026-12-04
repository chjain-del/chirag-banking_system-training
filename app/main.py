
from fastapi import FastAPI

app = FastAPI(title="Banking System API")

# Hardcoded sample data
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


# 1. Welcome endpoint
@app.get("/")
def home():
    return {"message": "Welcome to Banking System API"}


# 2. Get all accounts
@app.get("/accounts")
def get_accounts():
    return accounts


# 3. Get account by ID (Path Parameter)
@app.get("/accounts/{account_id}")
def get_account(account_id: int):
    for account in accounts:
        if account["account_id"] == account_id:
            return account

    return {"message": "Account not found"}


# 4. Search accounts (Query Parameter)
@app.get("/search")
def search_accounts(account_type: str = None):
    if account_type is None:
        return accounts

    result = [
        account for account in accounts
        if account["account_type"] == account_type
    ]

    return result
