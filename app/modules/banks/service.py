import json

from app.utils.logger import get_logger
from redis.exceptions import RedisError

from app.database.redis import redis_client

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.modules.banks.model import Bank
from app.modules.banks.schemas import (
    BankCreate,
    BankUpdate,
    BankPatch,
    BankOut
)
logger = get_logger(__name__)

CACHE_TTL = 300


def invalidate_bank_cache():

    try:
        keys = list(
            redis_client.scan_iter(match="banks:list:*")
        )

        if keys:
            redis_client.delete(*keys)

    except RedisError:
        logger.exception("Failed to invalidate bank cache")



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
        invalidate_bank_cache()
        return new_bank

    except IntegrityError:
        db.rollback()
        return None


# def get_all_banks(db: Session, skip: int = 0, limit: int = 10) -> list[Bank]:

#     return list(
#         db.scalars(
#             select(Bank).order_by(Bank.id.desc()).offset(skip).limit(limit)
#         ).all()
#     )
def get_all_banks(
    db: Session,
    skip: int = 0,
    limit: int = 10
):

    cache_key = f"banks:list:{skip}:{limit}"

    # 1. Check Redis cache
    try:
        cached_data = redis_client.get(cache_key)

        if cached_data:
            logger.info("Bank cache HIT: %s", cache_key)
            return json.loads(cached_data)

    except (RedisError, json.JSONDecodeError):
        logger.exception("Bank cache read failed")

    # 2. Cache MISS: Fetch from database
    logger.info("Bank cache MISS: %s", cache_key)

    banks = list(
        db.scalars(
            select(Bank)
            .order_by(Bank.id.desc())
            .offset(skip)
            .limit(limit)
        ).all()
    )

    # 3. Convert SQLAlchemy objects to JSON-compatible data
    bank_data = [
        BankOut.model_validate(bank).model_dump(mode="json")
        for bank in banks
    ]

    # 4. Store data in Redis for 5 minutes
    try:
        redis_client.setex(
            cache_key,
            CACHE_TTL,
            json.dumps(bank_data)
        )

    except RedisError:
        logger.exception("Bank cache write failed")

    return bank_data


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
        invalidate_bank_cache()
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
        invalidate_bank_cache()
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
    invalidate_bank_cache()
    return True
