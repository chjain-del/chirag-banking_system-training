
# # # from fastapi import FastAPI

# # # app = FastAPI(title="Banking System API")

# # # # Hardcoded sample data
# # # accounts = [
# # #     {
# # #         "account_id": 101,
# # #         "customer_name": "Rahul",
# # #         "account_type": "savings",
# # #         "balance": 50000.0
# # #     },
# # #     {
# # #         "account_id": 102,
# # #         "customer_name": "Amit",
# # #         "account_type": "current",
# # #         "balance": 100000.0
# # #     },
# # #     {
# # #         "account_id": 103,
# # #         "customer_name": "Priya",
# # #         "account_type": "savings",
# # #         "balance": 75000.0
# # #     }
# # # ]


# # # # 1. Welcome endpoint
# # # @app.get("/")
# # # def home():
# # #     return {"message": "Welcome to Banking System API"}


# # # # 2. Get all accounts
# # # @app.get("/accounts")
# # # def get_accounts():
# # #     return accounts


# # # # 3. Get account by ID (Path Parameter)
# # # @app.get("/accounts/{account_id}")
# # # def get_account(account_id: int):
# # #     for account in accounts:
# # #         if account["account_id"] == account_id:
# # #             return account

# # #     return {"message": "Account not found"}


# # # # 4. Search accounts (Query Parameter)
# # # @app.get("/search")
# # # def search_accounts(account_type: str = None):
# # #     if account_type is None:
# # #         return accounts

# # #     result = [
# # #         account for account in accounts
# # #         if account["account_type"] == account_type
# # #     ]

# # #     return result




# # from fastapi import FastAPI, HTTPException
# # from pydantic import BaseModel, Field
# # from typing import Literal


# # app = FastAPI(title="Banking System API")


# # # -------------------------------
# # # 1. Nested Pydantic Model
# # # -------------------------------

# # class Address(BaseModel):
# #     city: str = Field(min_length=2)
# #     state: str = Field(min_length=2)
# #     pincode: str = Field(min_length=6, max_length=6)


# # # -------------------------------
# # # 2. Request Model
# # # -------------------------------

# # class AccountCreate(BaseModel):
# #     customer_name: str = Field(min_length=2, max_length=50)
# #     account_type: Literal["savings", "current"]
# #     balance: float = Field(default=0.0, ge=0)
# #     address: Address | None = None


# # # -------------------------------
# # # 3. Response Model
# # # -------------------------------

# # class AccountResponse(BaseModel):
# #     account_id: int
# #     customer_name: str
# #     account_type: str
# #     balance: float
# #     address: Address | None = None


# # # -------------------------------
# # # 4. Hardcoded Sample Data
# # # -------------------------------

# # accounts = [
# #     {
# #         "account_id": 101,
# #         "customer_name": "Rahul",
# #         "account_type": "savings",
# #         "balance": 50000.0
# #     },
# #     {
# #         "account_id": 102,
# #         "customer_name": "Amit",
# #         "account_type": "current",
# #         "balance": 100000.0
# #     },
# #     {
# #         "account_id": 103,
# #         "customer_name": "Priya",
# #         "account_type": "savings",
# #         "balance": 75000.0
# #     }
# # ]


# # # -------------------------------
# # # 5. Welcome Endpoint
# # # -------------------------------

# # @app.get("/")
# # def home():
# #     return {"message": "Welcome to Banking System API"}


# # # -------------------------------
# # # 6. Get All Accounts
# # # -------------------------------

# # @app.get("/accounts", response_model=list[AccountResponse])
# # def get_accounts():
# #     return accounts


# # # -------------------------------
# # # 7. Get Account By ID
# # # -------------------------------

# # @app.get("/accounts/{account_id}", response_model=AccountResponse)
# # def get_account(account_id: int):

# #     for account in accounts:
# #         if account["account_id"] == account_id:
# #             return account

# #     raise HTTPException(
# #         status_code=404,
# #         detail="Account not found"
# #     )


# # # -------------------------------
# # # 8. Search Accounts
# # # -------------------------------

# # @app.get("/search", response_model=list[AccountResponse])
# # def search_accounts(account_type: str | None = None):

# #     if account_type is None:
# #         return accounts

# #     result = [
# #         account for account in accounts
# #         if account["account_type"] == account_type
# #     ]

# #     return result


# # # -------------------------------
# # # 9. Create Account (POST)
# # # -------------------------------

# # @app.post("/accounts", response_model=AccountResponse, status_code=201)
# # def create_account(account: AccountCreate):

# #     new_account = {
# #         "account_id": max(
# #             item["account_id"] for item in accounts
# #         ) + 1,
# #         "customer_name": account.customer_name,
# #         "account_type": account.account_type,
# #         "balance": account.balance,
# #         "address": (
# #             account.address.model_dump()
# #             if account.address else None
# #         )
# #     }

# #     accounts.append(new_account)

# #     return new_account


# from fastapi import FastAPI, Request, Response, Cookie, HTTPException

# from app.modules.accounts.router import router as accounts_router
# from app.modules.transactions.router import router as transactions_router


# app = FastAPI(title="Banking System API")

# app.include_router(
#     accounts_router,
#     prefix="/accounts",
#     tags=["Accounts"]
# )

# app.include_router(
#     transactions_router,
#     prefix="/transactions",
#     tags=["Transactions"]
# )


# # 1. Welcome endpoint
# @app.get("/")
# def home():
#     return {
#         "message": "Welcome to Banking System API"
#     }


# # 2. Include Accounts Router
# app.include_router(
#     accounts_router,
#     prefix="/accounts",
#     tags=["Accounts"]
# )


# # 3. Include Transactions Router
# app.include_router(
#     transactions_router,
#     prefix="/transactions",
#     tags=["Transactions"]
# )


# # 4. Read Request Header
# @app.get("/check-header")
# def check_header(request: Request):

#     api_key = request.headers.get("X-API-Key")

#     return {
#         "api_key": api_key
#     }


# # 5. Set Cookie
# @app.post("/login")
# def login(response: Response):

#     response.set_cookie(
#         key="session_id",
#         value="abc123",
#         httponly=True,
#         secure=False,
#         samesite="lax"
#     )

#     return {
#         "message": "Login successful"
#     }


# # 6. Read Cookie
# @app.get("/dashboard")
# def dashboard(
#     session_id: str | None = Cookie(default=None)
# ):

#     if session_id is None:
#         raise HTTPException(
#             status_code=401,
#             detail="Please login first"
#         )

#     return {
#         "message": "Welcome to dashboard",
#         "session_id": session_id
#     }



import asyncio
import time
import logging

from app.middleware.logging import logging_middleware

from app.middleware.rate_limit import rate_limit_middleware

from app.utils.logger import get_logger

from fastapi import FastAPI

from fastapi import Depends
from app.dependencies.api_key import verify_api_key,APIKeyChecker
from app.core.config import settings

from fastapi.middleware.cors import CORSMiddleware

from app.modules.users.router import router as users_router
from app.modules.auth.router import router as auth_router
from app.modules.profiles.router import router as profiles_router
from app.modules.banks.router import router as banks_router
from app.modules.branches.router import router as branches_router
from app.modules.accounts.router import router as accounts_router

api_key_checker = APIKeyChecker(settings.API_KEY)


app = FastAPI(
    title="Banking System API",
    description="A Banking System API built with FastAPI and PostgreSQL",
    version="1.0.0"
)
app.middleware("http")(logging_middleware)
app.middleware("http")(rate_limit_middleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def welcome():
    return {
        "message": "Welcome to Banking System API"
    }

@app.get("/api/v1/test-api-key")
def test_api_key(
    verified: bool = Depends(verify_api_key)
):
    return {
        "message": "API Key verified successfully",
        "verified": verified
    }

@app.get("/api/v1/test-class-api-key")
def test_class_api_key(
    verified: bool = Depends(api_key_checker)
):
    return {
        "message": "Class-based API Key verified successfully",
        "verified": verified
    }

@app.get("/sync-test")
def sync_test():
    time.sleep(3)
    return {"message": "Sync completed"}


@app.get("/async-test")
async def async_test():
    await asyncio.sleep(3)
    return {"message": "Async completed"}

app.include_router(users_router,prefix="/api/v1")
app.include_router(auth_router,prefix="/api/v1/auth",tags=["Authentication"])
app.include_router(profiles_router,prefix="/api/v1")
app.include_router(banks_router, prefix="/api/v1")
app.include_router(branches_router, prefix="/api/v1")
app.include_router(accounts_router, prefix="/api/v1")