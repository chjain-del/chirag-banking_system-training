
from pydantic import BaseModel, Field, EmailStr, model_validator


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"



class LogoutRequest(BaseModel):
    refresh_token: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str

# class ResetPasswordRequest(BaseModel):
#     token: str = Field(min_length=20)
#     new_password: str = Field(min_length=8, max_length=128)





class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class VerifyOTPRequest(BaseModel):
    email: EmailStr
    otp: str = Field(pattern=r"^[0-9]{6}$")


class ResetPasswordRequest(BaseModel):
    reset_token: str
    new_password: str = Field(min_length=8)
    confirm_password: str

    @model_validator(mode="after")
    def check_passwords(self):
        if self.new_password != self.confirm_password:
            raise ValueError("Passwords do not match")

        return self





class ChangePasswordRequest(BaseModel):

    old_password: str

    new_password: str = Field(min_length=8)

    confirm_password: str

    @model_validator(mode="after")
    def validate_passwords(self):

        if self.new_password != self.confirm_password:
            raise ValueError("New password and confirm password do not match")

        if self.old_password == self.new_password:
            raise ValueError("New password must be different from old password")

        return self    