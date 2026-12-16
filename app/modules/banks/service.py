
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.modules.banks.model import Bank
from app.modules.banks.schemas import (
    BankCreate,
    BankUpdate,
    BankPatch,
)


def create_bank(db: Session, bank_data: BankCreate) -> Bank | None:

    existing_bank = db.scalar(
        select(Bank).where(
            (Bank.name == bank_data.name)
            | (Bank.code == bank_data.code)
        )
    )

    if existing_bank:
        return None

    new_bank = Bank(**bank_data.model_dump())

    try:
        db.add(new_bank)
        db.commit()
        db.refresh(new_bank)
        return new_bank

    except IntegrityError:
        db.rollback()
        return None


def get_all_banks(db: Session, skip: int = 0, limit: int = 10) -> list[Bank]:

    return list(
        db.scalars(
            select(Bank).order_by(Bank.id.desc()).offset(skip).limit(limit)
        ).all()
    )


def get_bank_by_id(db: Session, bank_id: int) -> Bank | None:

    return db.scalar(
        select(Bank).where(Bank.id == bank_id)
    )


def update_bank(
    db: Session,
    bank_id: int,
    bank_data: BankUpdate
) -> Bank | None:

    bank = get_bank_by_id(db, bank_id)

    if bank is None:
        return None

    update_data = bank_data.model_dump()

    for field, value in update_data.items():
        setattr(bank, field, value)

    try:
        db.commit()
        db.refresh(bank)
        return bank

    except IntegrityError:
        db.rollback()
        return None


def patch_bank(
    db: Session,
    bank_id: int,
    bank_data: BankPatch
) -> Bank | None:

    bank = get_bank_by_id(db, bank_id)

    if bank is None:
        return None

    update_data = bank_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(bank, field, value)

    try:
        db.commit()
        db.refresh(bank)
        return bank

    except IntegrityError:
        db.rollback()
        return None


def delete_bank(db: Session, bank_id: int) -> bool:

    bank = get_bank_by_id(db, bank_id)

    if bank is None:
        return False

    db.delete(bank)
    db.commit()

    return True
