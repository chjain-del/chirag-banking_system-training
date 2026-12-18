
import secrets

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.modules.accounts.model import Account
from app.modules.accounts.schema import AccountCreate
from app.modules.banks.model import Bank
from app.modules.branches.model import Branch
from app.modules.users.model import User

from app.utils.logger import get_logger

logger = get_logger(__name__)


def generate_account_number(db: Session) -> str:
    """Generate a unique 16-digit account number."""

    while True:
        account_number = str(secrets.randbelow(9_000_000_000_000_000)
                             + 1_000_000_000_000_000)

        existing = db.scalar(
            select(Account).where(
                Account.account_number == account_number
            )
        )

        if not existing:
            return account_number


def create_account(
    db: Session,
    account_data: AccountCreate,
    current_user: User
) -> Account:

    # Check bank
    bank = db.get(Bank, account_data.bank_id)

    if not bank or not bank.is_active:
        raise ValueError("Bank does not exist or is inactive")

    # Check branch
    branch = db.get(Branch, account_data.branch_id)

    if not branch or not branch.is_active:
        raise ValueError("Branch does not exist or is inactive")

    # Check whether branch belongs to selected bank
    if branch.bank_id != bank.id:
        raise ValueError("Selected branch does not belong to this bank")

    account = Account(
        account_number=generate_account_number(db),
        user_id=current_user.id,
        bank_id=bank.id,
        branch_id=branch.id,
        account_type=account_data.account_type,
        balance=0,
        currency="INR",
        status="pending"
    )

    try:
        db.add(account)
        db.commit()
        db.refresh(account)
        return account

    except IntegrityError:
        db.rollback()
        raise ValueError("Could not create account. Please try again.")


def get_all_accounts(db: Session, skip: int = 0, limit: int = 10)-> list[Account]:
    return db.scalars(
        select(Account).order_by(Account.id.desc()).offset(skip).limit(limit)
    ).all()


def get_my_accounts(db: Session, user_id: int,  skip: int = 0, limit: int = 10):
    return db.scalars(
        select(Account)
        .where(Account.user_id == user_id)
        .order_by(Account.id.desc()).offset(skip).limit(limit)
    ).all()


def get_account_by_id(db: Session, account_id: int):
    return db.scalar(
        select(Account).where(Account.id == account_id)
    )


def approve_account(db: Session, account_id: int):
    account = get_account_by_id(db, account_id)

    if not account:
        logger.warning("Account not found: %s", account_id)
        raise LookupError("Account not found")

    if account.status != "pending":
        logger.warning(
            "Account is not pending: %s",
            account_id
        )
        raise ValueError("Only pending accounts can be approved")

    try:
        account.status = "active"

        db.commit()
        db.refresh(account)
        logger.info(
            "Account approved successfully: %s",
            account.id
        )

        return account

    except Exception:
        db.rollback()
        logger.exception(
            "Account approval failed: %s",
            account_id
        )
        raise


def reject_account(db: Session, account_id: int):
    account = get_account_by_id(db, account_id)

    if not account:
        raise LookupError("Account not found")

    if account.status != "pending":
        raise ValueError("Only pending accounts can be rejected")

    account.status = "rejected"

    db.commit()
    db.refresh(account)

    return account

def get_pending_accounts(
    db: Session,
    skip: int = 0,
    limit: int = 10
):
    query = (
        select(Account)
        .where(Account.status == "pending")
        .order_by(Account.id.desc())
        .offset(skip)
        .limit(limit)
    )

    return db.scalars(query).all()


def get_account_balance(
    db: Session,
    account_id: int
):
    account = db.get(Account, account_id)

    if not account:
        raise LookupError("Account not found")

    return {
        "account_id": account.id,
        "account_number": account.account_number,
        "balance": account.balance,
        "currency": account.currency,
        "status": account.status
    }


def freeze_account(
    db: Session,
    account_id: int
):
    account = db.get(Account, account_id)

    if not account:
        raise LookupError("Account not found")

    if account.status != "active":
        raise ValueError("Only active accounts can be frozen")

    try:
        account.status = "frozen"
        db.commit()
        db.refresh(account)
        return account

    except Exception:
        db.rollback()
        raise


def unfreeze_account(
    db: Session,
    account_id: int
):
    account = db.get(Account, account_id)

    if not account:
        raise LookupError("Account not found")

    if account.status != "frozen":
        raise ValueError("Only frozen accounts can be unfrozen")

    try:
        account.status = "active"
        db.commit()
        db.refresh(account)
        return account

    except Exception:
        db.rollback()
        raise

def close_account(
    db: Session,
    account_id: int
):
    account = db.get(Account, account_id)

    if not account:
        raise LookupError("Account not found")

    if account.status != "active":
        raise ValueError(
            "Only active accounts can be closed"
        )

    if account.balance != 0:
        raise ValueError(
            "Account cannot be closed because balance is not zero"
        )

    # Pending transaction validation yahan add karni hai
    # Transaction model aur status values confirm karne ke baad.

    try:
        account.status = "closed"
        db.commit()
        db.refresh(account)
        return account

    except Exception:
        db.rollback()
        raise


def get_accounts_by_bank(
    db: Session,
    bank_id: int,
    skip: int = 0,
    limit: int = 10
):
    bank = db.get(Bank, bank_id)

    if not bank:
        raise LookupError("Bank not found")

    query = (
        select(Account)
        .where(Account.bank_id == bank_id)
        .order_by(Account.id.desc())
        .offset(skip)
        .limit(limit)
    )

    return db.scalars(query).all()


def get_accounts_by_branch(
    db: Session,
    branch_id: int,
    skip: int = 0,
    limit: int = 10
):
    branch = db.get(Branch, branch_id)

    if not branch:
        raise LookupError("Branch not found")

    query = (
        select(Account)
        .where(Account.branch_id == branch_id)
        .order_by(Account.id.desc())
        .offset(skip)
        .limit(limit)
    )

    return db.scalars(query).all()