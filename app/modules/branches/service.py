
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.modules.accounts.model import Account
from app.modules.branches.model import Branch
from app.modules.branches.schemas import (
    BranchCreate,
    BranchUpdate,
    BranchPatch,
)
from app.modules.banks.model import Bank


def create_branch(
    db: Session,
    branch_data: BranchCreate
) -> Branch | None:

    bank = db.scalar(
        select(Bank).where(
            Bank.id == branch_data.bank_id,
            Bank.is_active.is_(True)
        )
    )

    if bank is None:
        return None

    new_branch = Branch(**branch_data.model_dump())

    try:
        db.add(new_branch)
        db.commit()
        db.refresh(new_branch)
        return new_branch

    except IntegrityError:
        db.rollback()
        return None


def get_all_branches(
    db: Session,
    bank_id: int | None = None,
    skip: int = 0,
    limit: int = 10
) -> list[Branch]:

    query = select(Branch)

    if bank_id is not None:
        query = query.where(Branch.bank_id == bank_id)

    return list(
        db.scalars(query.order_by(Branch.id.desc()).offset(skip).limit(limit)).all()
    )


def get_branch_by_id(
    db: Session,
    branch_id: int
) -> Branch | None:

    return db.scalar(
        select(Branch).where(Branch.id == branch_id)
    )


def update_branch(
    db: Session,
    branch_id: int,
    branch_data: BranchUpdate
) -> Branch | None:

    branch = get_branch_by_id(db, branch_id)

    if branch is None:
        return None

    update_data = branch_data.model_dump()

    for field, value in update_data.items():
        setattr(branch, field, value)

    try:
        db.commit()
        db.refresh(branch)
        return branch

    except IntegrityError:
        db.rollback()
        return None


def patch_branch(
    db: Session,
    branch_id: int,
    branch_data: BranchPatch
) -> Branch | None:

    branch = get_branch_by_id(db, branch_id)

    if branch is None:
        return None

    update_data = branch_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(branch, field, value)

    try:
        db.commit()
        db.refresh(branch)
        return branch

    except IntegrityError:
        db.rollback()
        return None


def deactivate_branch(
    db: Session,
    branch_id: int
) -> Branch | None:

    branch = get_branch_by_id(db, branch_id)

    if branch is None:
        return None

    if not branch.is_active:
        raise ValueError("Branch is already deactivated")

    # 2. Check active accounts in this branch
    active_account = db.scalar(
        select(Account.id).where(
            Account.branch_id == branch_id,
            Account.status == "active"
        ).limit(1)
    )

    # 3. Prevent deactivation if active accounts exist
    if active_account is not None:
        raise ValueError(
            "Cannot deactivate branch with active accounts"
        )

    branch.is_active = False

    try:
        db.commit()
        db.refresh(branch)
        return branch
    except Exception:
        db.rollback()
        raise
