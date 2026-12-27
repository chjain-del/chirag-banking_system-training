
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.modules.accounts.tasks import send_account_approved_email_task
from app.database.connection import get_db
from app.dependencies.auth import get_current_user
from app.core.permissions import require_roles

from app.modules.accounts.schema import AccountBalanceOut, AccountCreate, AccountOut
from app.modules.accounts import service
from app.dependencies.pagination import pagination

from app.utils.logger import get_logger

logger = get_logger(__name__)


router = APIRouter(
    prefix="/accounts",
    tags=["Accounts"]
)


# 1. Customer applies for a new account
@router.post(
    "/",
    response_model=AccountOut,
    status_code=status.HTTP_201_CREATED
)
def apply_for_account(
    account_data: AccountCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("customer"))
):
    try:
        return service.create_account(
            db=db,
            account_data=account_data,
            current_user=current_user
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )


# 2. Admin gets all accounts
@router.get(
    "/",
    response_model=list[AccountOut]
)
def get_all_accounts(
    page: dict = Depends(pagination),
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin"))
):
    return service.get_all_accounts(db, skip=page["skip"], limit=page["limit"])


# 3. Customer gets their own accounts
@router.get(
    "/me",
    response_model=list[AccountOut]
)
def get_my_accounts(
    page: dict = Depends(pagination),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return service.get_my_accounts(
        db=db,
        user_id=current_user.id,
        skip=page["skip"],
        limit=page["limit"]
    )


# 4. Get account by ID
@router.get(
    "/{account_id}",
    response_model=AccountOut
)
def get_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    account = service.get_account_by_id(db, account_id)

    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )

    # Customer can only access their own account
    if (
        current_user.role != "admin"
        and account.user_id != current_user.id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not allowed to access this account"
        )

    return account


# 5. Admin approves account
# @router.patch(
#     "/{account_id}/approve",
#     response_model=AccountOut
# )

# @router.patch("/{account_id}/approve")
# def approve_account(
#     account_id: int,
#     background_tasks: BackgroundTasks,
#     db: Session = Depends(get_db),
#     current_user=Depends(require_roles("admin"))
# ):
#     try:
#         # Step 1: Approve account in database
#         account = service.approve_account(db, account_id)

#         # Step 2: Schedule customer email
#         background_tasks.add_task(
#             send_account_approved_email,
#             account.user.email,
#             account.account_number
#         )
#         logger.info(
#             "Account approval email scheduled: %s",
#         )

#         # Step 3: Return API response
#         return {
#             "message": "Account approved successfully",
#             "account": account
#         }

#     except LookupError as error:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail=str(error)
#         )

#     except ValueError as error:
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail=str(error)
#         )

@router.patch("/{account_id}/approve")
def approve_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin"))
):
    try:
        # Step 1: Approve account in database
        account = service.approve_account(db, account_id)

        # Step 2: Send task to Celery queue
        send_account_approved_email_task.delay(
            account.user.email,
            account.account_number
        )

        logger.info(
            "Account approval email task queued: %s",
            account.id
        )

        # Step 3: Return API response
        return {
            "message": "Account approved successfully",
            "account": account
        }

    except LookupError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )


# 6. Admin rejects account
@router.patch(
    "/{account_id}/reject",
    response_model=AccountOut
)
def reject_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin"))
):
    try:
        return service.reject_account(db, account_id)

    except LookupError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )

@router.get(
    "/pending",
    response_model=list[AccountOut]
)
def get_pending_accounts(
    page: dict = Depends(pagination),
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin"))
):
    return service.get_pending_accounts(
        db=db,
        skip=page["skip"],
        limit=page["limit"]
    )


@router.get(
    "/{account_id}/balance",
    response_model=AccountBalanceOut
)
def get_account_balance(
    account_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    account = service.get_account_by_id(db, account_id)

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    if (
        current_user.role != "admin"
        and account.user_id != current_user.id
    ):
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to access this account"
        )

    return service.get_account_balance(db, account_id)


@router.patch(
    "/{account_id}/freeze",
    response_model=AccountOut
)
def freeze_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin"))
):
    try:
        return service.freeze_account(db, account_id)

    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

@router.patch(
    "/{account_id}/unfreeze",
    response_model=AccountOut
)
def unfreeze_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin"))
):
    try:
        return service.unfreeze_account(db, account_id)

    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

@router.patch(
    "/{account_id}/close",
    response_model=AccountOut
)
def close_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    account = service.get_account_by_id(db, account_id)

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    if current_user.role != "admin":
        if (
            current_user.role != "customer"
            or account.user_id != current_user.id
    ):
            raise HTTPException(
                status_code=403,
                detail="You are not allowed to close this account"
            )

    try:
        return service.close_account(db, account_id)

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.get(
    "/bank/{bank_id}",
    response_model=list[AccountOut]
)
def get_accounts_by_bank(
    bank_id: int,
    page: dict = Depends(pagination),
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin"))
):
    try:
        return service.get_accounts_by_bank(
            db=db,
            bank_id=bank_id,
            skip=page["skip"],
            limit=page["limit"]
        )

    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.get(
    "/branch/{branch_id}",
    response_model=list[AccountOut]
)
def get_accounts_by_branch(
    branch_id: int,
    page: dict = Depends(pagination),
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin"))
):
    try:
        return service.get_accounts_by_branch(
            db=db,
            branch_id=branch_id,
            skip=page["skip"],
            limit=page["limit"]
        )

    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))                