from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.dependencies.auth import get_current_user

from app.modules.profiles.schema import ProfileCreate, ProfileOut, ProfilePatch, ProfileUpdate
from app.modules.profiles.service import create_profile, delete_profile, get_profile, patch_profile, update_profile


router = APIRouter(
    prefix="/profiles",
    tags=["Profiles"]
)


@router.post(
    "/",
    response_model=ProfileOut,
    status_code=status.HTTP_201_CREATED
)
def create_user_profile(
    profile_data: ProfileCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    try:
        profile = create_profile(
            db=db,
            user_id=current_user.id,
            profile_data=profile_data
        )

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Profile already exists for this user"
        )

    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Profile already exists for this user"
        )

    return profile


@router.get(
    "/me",
    response_model=ProfileOut,
    status_code=status.HTTP_200_OK
)
def get_user_profile(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    profile = get_profile(
        db=db,
        user_id=current_user.id
    )

    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found"
        )

    return profile


@router.put(
    "/me",
    response_model=ProfileOut,
    status_code=status.HTTP_200_OK
)
def update_user_profile(
    profile_data: ProfileUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    profile = update_profile(
        db=db,
        user_id=current_user.id,
        profile_data=profile_data
    )

    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found"
        )

    return profile



@router.patch(
    "/me",
    response_model=ProfileOut,
    status_code=status.HTTP_200_OK
)
def patch_user_profile(
    profile_data: ProfilePatch,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    profile = patch_profile(
        db=db,
        user_id=current_user.id,
        profile_data=profile_data
    )

    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found"
        )

    return profile


@router.delete(
    "/me",
    status_code=status.HTTP_200_OK
)
def delete_user_profile(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    deleted = delete_profile(
        db=db,
        user_id=current_user.id
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found"
        )

    return {
        "message": "Profile deleted successfully"
    }
