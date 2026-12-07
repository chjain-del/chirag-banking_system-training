from fastapi import APIRouter, HTTPException

router = APIRouter()

transactions = [
    {
        "transaction_id": 1,
        "account_id": 101,
        "transaction_type": "deposit",
        "amount": 5000
    },
    {
        "transaction_id": 2,
        "account_id": 102,
        "transaction_type": "withdraw",
        "amount": 2000
    }
]


# GET: All transactions
@router.get("/")
def get_transactions():
    return transactions


# GET: Transaction by ID
@router.get("/{transaction_id}")
def get_transaction(transaction_id: int):

    for transaction in transactions:
        if transaction["transaction_id"] == transaction_id:
            return transaction

    raise HTTPException(
        status_code=404,
        detail=f"Transaction with ID {transaction_id} not found"
    )