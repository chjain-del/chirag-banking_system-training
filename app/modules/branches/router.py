
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.database.connection import get_db
from app.core.permissions import require_roles

from app.modules.branches.schemas import (
    BranchCreate,
    BranchUpdate,
    BranchPatch,
    BranchOut,
)

from app.modules.branches import service
from app.modules.banks.model import Bank
from app.dependencies.pagination import pagination


router = APIRouter(
    prefix="/branches",
    tags=["Branches"]
)


# Create Branch (Admin Only)
@router.post(
    "/",
    response_model=BranchOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("admin"))]
)
def create_branch(
    branch_data: BranchCreate,
    db: Session = Depends(get_db)
):

    bank = db.scalar(
        select(Bank).where(
            Bank.id == branch_data.bank_id,
            Bank.is_active.is_(True)
        )
    )

    if bank is None:
        raise HTTPException(
            status_code=404,
            detail="Bank not found or inactive"
        )

    branch = service.create_branch(db, branch_data)

    if branch is None:
        raise HTTPException(
            status_code=409,
            detail="Branch code or IFSC code already exists"
        )

    return branch


# Get All Branches
@router.get(
    "/",
    response_model=list[BranchOut]
)
def get_all_branches(
    bank_id: int | None = None,
    page: dict = Depends(pagination),
    db: Session = Depends(get_db)
):

    return service.get_all_branches(db, bank_id, skip=page["skip"], limit=page["limit"])


# Get Branch By ID
@router.get(
    "/{branch_id}",
    response_model=BranchOut
)
def get_branch_by_id(
    branch_id: int,
    db: Session = Depends(get_db)
):

    branch = service.get_branch_by_id(db, branch_id)

    if branch is None:
        raise HTTPException(
            status_code=404,
            detail="Branch not found"
        )

    return branch


# PUT Update Branch (Admin Only)
@router.put(
    "/{branch_id}",
    response_model=BranchOut,
    dependencies=[Depends(require_roles("admin"))]
)
def update_branch(
    branch_id: int,
    branch_data: BranchUpdate,
    db: Session = Depends(get_db)
):

    existing_branch = service.get_branch_by_id(db, branch_id)

    if existing_branch is None:
        raise HTTPException(
            status_code=404,
            detail="Branch not found"
        )

    branch = service.update_branch(db, branch_id, branch_data)

    if branch is None:
        raise HTTPException(
            status_code=409,
            detail="Branch code or IFSC code already exists"
        )

    return branch


# PATCH Update Branch (Admin Only)
@router.patch(
    "/{branch_id}",
    response_model=BranchOut,
    dependencies=[Depends(require_roles("admin"))]
)
def patch_branch(
    branch_id: int,
    branch_data: BranchPatch,
    db: Session = Depends(get_db)
):

    existing_branch = service.get_branch_by_id(db, branch_id)

    if existing_branch is None:
        raise HTTPException(
            status_code=404,
            detail="Branch not found"
        )

    branch = service.patch_branch(db, branch_id, branch_data)

    if branch is None:
        raise HTTPException(
            status_code=409,
            detail="Branch code or IFSC code already exists"
        )

    return branch


# Deactivate Branch (Admin Only)
@router.patch(
    "/{branch_id}/deactivate",
    response_model=BranchOut,
    dependencies=[Depends(require_roles("admin"))]
)
def deactivate_branch(
    branch_id: int,
    db: Session = Depends(get_db)
):

    try:
        branch = service.deactivate_branch(db, branch_id)

        if branch is None:
            raise HTTPException(
                status_code=404,
                detail="Branch not found"
            )

        return branch

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )
