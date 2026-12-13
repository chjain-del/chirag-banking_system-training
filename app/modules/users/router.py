from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.orm import Session

from app.core.permissions import require_roles
from app.database.connection import get_db
from app.modules.users.model import User
from app.modules.users.schema import UserCreate, UserOut, UserPartialUpdate, UserStatusResponse, UserUpdate
from app.modules.users import service
from app.dependencies.auth import get_current_user


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


@router.post(
    "/register",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED
)
def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):

    try:

        new_user = service.register_user(
            db=db,
            user_data=user_data
        )

        return new_user

    except service.UserAlreadyExistsError as exc:

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc)
        )


@router.get("/", response_model=list[UserOut])
def get_all_users(
    db: Session = Depends(get_db)
):
    users = service.get_all_users(db)
    return users


@router.get("/{user_id:int}", response_model=UserOut)
def get_user_by_id(
    user_id: int = Path(gt=0),
    db: Session = Depends(get_db)
):
    user = service.get_user_by_id(db, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return user

@router.put("/{user_id}", response_model=UserOut)
def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db)
):
    try:
        user = service.update_user(
            db=db,
            user_id=user_id,
            user_data=user_data
        )

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        return user

    except service.UserAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc)
        )


@router.patch("/{user_id}", response_model=UserOut)
def partial_update_user(
    user_id: int,
    user_data: UserPartialUpdate,
    db: Session = Depends(get_db)
):
    try:
        user = service.partial_update_user(
            db=db,
            user_id=user_id,
            user_data=user_data
        )

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        return user

    except service.UserAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc)
        )



@router.patch(
    "/{user_id}/deactivate",
    response_model=UserStatusResponse
)
def deactivate_user(
    user_id: int,
    db: Session = Depends(get_db)
):

    user = service.deactivate_user(
        db=db,
        user_id=user_id
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return {
        "message": "User deactivated successfully",
        "user": user
    }


@router.patch(
    "/{user_id}/activate",
    response_model=UserStatusResponse
)
def activate_user(
    user_id: int,
    db: Session = Depends(get_db)
):

    user = service.activate_user(
        db=db,
        user_id=user_id
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return {
        "message": "User activated successfully",
        "user": user
    }


@router.get(
    "/active",
    response_model=list[UserOut]
)
def get_active_users(
    db: Session = Depends(get_db)
):

    users = service.get_active_users(db)

    return users



@router.get("/deactivated", response_model=list[UserOut])
def get_deactivated_users(
    db: Session = Depends(get_db)
):
    users = service.get_deactivated_users(db)

    return users



@router.delete("/{user_id:int}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db)
):
    user = service.delete_user(db, user_id)

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "message": "User deleted successfully",
        "user_id": user_id
    }


    
@router.get("/me", response_model=UserOut)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user


@router.get("/admin-only")
def admin_only(
    current_user: User = Depends(require_roles("admin"))
):
    return {
        "message": "Welcome Admin",
        "user_id": current_user.id
    }
