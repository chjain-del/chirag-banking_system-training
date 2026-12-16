
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.core.permissions import require_roles

from app.modules.banks.schemas import (
    BankCreate,
    BankUpdate,
    BankPatch,
    BankOut,
)

from app.modules.banks import service
from app.dependencies.pagination import pagination


router = APIRouter(
    prefix="/banks",
    tags=["Banks"]
)


# Create Bank (Admin Only)
@router.post(
    "/",
    response_model=BankOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("admin"))]
)
def create_bank(
    bank_data: BankCreate,
    db: Session = Depends(get_db)
):

    bank = service.create_bank(db, bank_data)

    if bank is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Bank name or code already exists"
        )

    return bank


# Get All Banks
@router.get(
    "/",
    response_model=list[BankOut]
)
def get_all_banks(
    page: dict = Depends(pagination),
    db: Session = Depends(get_db)
):

    return service.get_all_banks(db,skip=page["skip"],limit=page["limit"])


# Get Bank By ID
@router.get(
    "/{bank_id}",
    response_model=BankOut
)
def get_bank_by_id(
    bank_id: int,
    db: Session = Depends(get_db)
):

    bank = service.get_bank_by_id(db, bank_id)

    if bank is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bank not found"
        )

    return bank


# PUT Update Bank (Admin Only)
@router.put(
    "/{bank_id}",
    response_model=BankOut,
    dependencies=[Depends(require_roles("admin"))]
)
def update_bank(
    bank_id: int,
    bank_data: BankUpdate,
    db: Session = Depends(get_db)
):

    bank = service.update_bank(db, bank_id, bank_data)

    if bank is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Bank not found or bank name/code already exists"
        )

    return bank


# PATCH Update Bank (Admin Only)
@router.patch(
    "/{bank_id}",
    response_model=BankOut,
    dependencies=[Depends(require_roles("admin"))]
)
def patch_bank(
    bank_id: int,
    bank_data: BankPatch,
    db: Session = Depends(get_db)
):

    bank = service.patch_bank(db, bank_id, bank_data)

    if bank is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Bank not found or bank name/code already exists"
        )

    return bank


# Delete Bank (Admin Only)
@router.delete(
    "/{bank_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_roles("admin"))]
)
def delete_bank(
    bank_id: int,
    db: Session = Depends(get_db)
):

    deleted = service.delete_bank(db, bank_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bank not found"
        )

    return {
        "message": "Bank deleted successfully"
    }
