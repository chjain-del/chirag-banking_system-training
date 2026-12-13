
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.dependencies.auth import get_current_user
from app.modules.auth import service
from app.modules.auth.schemas import ChangePasswordRequest, ForgotPasswordRequest, TokenResponse, LogoutRequest, RefreshTokenRequest, ResetPasswordRequest, VerifyOTPRequest
from app.modules.users.model import User

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    result = service.login_user(
        db=db,
        email=form_data.username,
        password=form_data.password
    )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return result


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/login"
)


@router.post("/logout")
def logout(
    request: LogoutRequest,
    access_token: str = Depends(oauth2_scheme)
):
    success = service.logout_user(
        access_token=access_token,
        refresh_token=request.refresh_token
    )

    if not success:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    return {
        "message": "Logout successful"
    }


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(
    request: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    result = service.refresh_user_token(
        db=db,
        refresh_token=request.refresh_token
    )

    if result is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired refresh token"
        )

    return result

# @router.post("/reset-password")
# def reset_password(
#     request: ResetPasswordRequest,
#     db: Session = Depends(get_db)
# ):

#     success = service.reset_user_password(
#         db=db,
#         token=request.token,
#         new_password=request.new_password
#     )

#     if not success:
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="Invalid or expired password reset token"
#         )

#     return {
#         "message": "Password reset successfully"
#     }

@router.post("/forgot-password")
def forgot_password(
    request: ForgotPasswordRequest,
    db: Session = Depends(get_db)
):
    service.forgot_password(
        db=db,
        email=str(request.email).lower()
    )

    return {
        "message": "If the email is registered, an OTP has been generated."
    }


@router.post("/verify-otp")
def verify_otp(
    request: VerifyOTPRequest
):
    reset_token = service.verify_password_otp(
        email=str(request.email).lower(),
        otp=request.otp
    )

    if not reset_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired OTP"
        )

    return {
        "message": "OTP verified successfully",
        "reset_token": reset_token
    }


@router.post("/reset-password")
def reset_password(
    request: ResetPasswordRequest,
    db: Session = Depends(get_db)
):
    success = service.reset_password(
        db=db,
        reset_token=request.reset_token,
        new_password=request.new_password
    )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token"
        )

    return {
        "message": "Password reset successfully"
    }

@router.post("/change-password")
def change_password(
    request: ChangePasswordRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    success = service.change_user_password(
        db=db,
        user=current_user,
        old_password=request.old_password,
        new_password=request.new_password
    )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Old password is incorrect"
        )

    return {
        "message": "Password changed successfully"
    }   