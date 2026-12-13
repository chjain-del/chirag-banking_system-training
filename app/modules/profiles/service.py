from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.profiles.model import Profile
from app.modules.profiles.schema import ProfileCreate, ProfilePatch, ProfileUpdate


def create_profile(
    db: Session,
    user_id: int,
    profile_data: ProfileCreate
) -> Profile | None:

    # Check existing profile
    existing_profile = db.scalar(
        select(Profile).where(
            Profile.user_id == user_id
        )
    )

    if existing_profile:
        return None

    # Create new profile
    new_profile = Profile(
        user_id=user_id,
        **profile_data.model_dump()
    )

    db.add(new_profile)
    db.commit()
    db.refresh(new_profile)

    return new_profile



def get_profile(
    db: Session,
    user_id: int
) -> Profile | None:

    profile = db.scalar(
        select(Profile).where(
            Profile.user_id == user_id
        )
    )

    return profile



def update_profile(
    db: Session,
    user_id: int,
    profile_data: ProfileUpdate
) -> Profile | None:

    profile = db.scalar(
        select(Profile).where(Profile.user_id == user_id)
    )

    if profile is None:
        return None

    update_data = profile_data.model_dump()

    for field, value in update_data.items():
        setattr(profile, field, value)

    db.commit()
    db.refresh(profile)

    return profile


def patch_profile(
    db: Session,
    user_id: int,
    profile_data: ProfilePatch
) -> Profile | None:

    profile = db.scalar(
        select(Profile).where(Profile.user_id == user_id)
    )

    if profile is None:
        return None

    update_data = profile_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(profile, field, value)

    db.commit()
    db.refresh(profile)

    return profile



def delete_profile(
    db: Session,
    user_id: int
) -> bool:

    profile = db.scalar(
        select(Profile).where(
            Profile.user_id == user_id
        )
    )

    if profile is None:
        return False

    db.delete(profile)
    db.commit()

    return True
