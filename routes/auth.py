import boto3
from fastapi import APIRouter, HTTPException, Response, Cookie
from fastapi.params import Depends
from sqlalchemy.orm import Session

from config import secret_keys
from db.db import get_db
from db.middleware.auth_middleware import get_current_user
from db.models.user import User
from helper.auth_helper import get_secret_hash
from pydantic_models.auth_models import (
    SignupRequest,
    LoginRequest,
    ConfirmSignupRequest,
)

router = APIRouter(tags=["auth"])

# cognito client
cognito_client = boto3.client("cognito-idp", region_name=secret_keys.REGION_NAME)


@router.post("/signup")
async def signup_user(data: SignupRequest, db: Session = Depends(get_db)):
    try:
        secret_hash = get_secret_hash(
            data.email, secret_keys.COGNITO_CLIENT_ID, secret_keys.COGNITO_CLIENT_SECRET
        )

        response = cognito_client.sign_up(
            ClientId=secret_keys.COGNITO_CLIENT_ID,
            Username=data.email,
            Password=data.password,
            SecretHash=secret_hash,
            UserAttributes=[
                {
                    "Name": "email",
                    "Value": data.email,
                },
                {
                    "Name": "name",
                    "Value": data.name,
                },
            ],
        )

        cognito_sub = response.get("UserSub")

        if not cognito_sub:
            raise HTTPException(status_code=400, detail="User does not exist")

        new_user = User(name=data.name, email=data.email, cognito_sub=cognito_sub)
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return {"message": "User created successfully. Please verify your email"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Something went wrong. {e}")


@router.post("/login")
async def login_user(data: LoginRequest, response: Response):
    """
    Test with postman if you want to see cookie data
    """
    try:
        secret_hash = get_secret_hash(
            data.email, secret_keys.COGNITO_CLIENT_ID, secret_keys.COGNITO_CLIENT_SECRET
        )

        cognito_response = cognito_client.initiate_auth(
            ClientId=secret_keys.COGNITO_CLIENT_ID,
            AuthFlow="USER_PASSWORD_AUTH",
            AuthParameters={
                "USERNAME": data.email,
                "PASSWORD": data.password,
                "SECRET_HASH": secret_hash,
            },
        )

        auth_result = cognito_response.get("AuthenticationResult")

        if not auth_result:
            raise HTTPException(status_code=400, detail="User does not exist")

        access_token = auth_result.get("AccessToken")
        refresh_token = auth_result.get("RefreshToken")

        response.set_cookie(
            key="access_token",
            value=access_token,
            httponly=True,
            secure=True,
        )

        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            secure=True,
        )

        return {"message": "Login successful"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Something went wrong. {e}")


@router.post("/confirm-signup")
async def confirm_signup(data: ConfirmSignupRequest):
    try:
        secret_hash = get_secret_hash(
            data.email, secret_keys.COGNITO_CLIENT_ID, secret_keys.COGNITO_CLIENT_SECRET
        )

        response = cognito_client.confirm_sign_up(
            ClientId=secret_keys.COGNITO_CLIENT_ID,
            Username=data.email,
            ConfirmationCode=data.otp,
            SecretHash=secret_hash,
        )

        return {"message": "User confirmation successful"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Something went wrong. {e}")


@router.post("/refresh")
async def refresh_token(
    refresh_token: str = Cookie(None),
    user_cognito_sub: str = Cookie(None),
    response: Response = None,
):
    """
    Test endpoint in postman
    """
    try:
        secret_hash = get_secret_hash(
            user_cognito_sub,
            secret_keys.COGNITO_CLIENT_ID,
            secret_keys.COGNITO_CLIENT_SECRET,
        )

        cognito_response = cognito_client.initiate_auth(
            ClientId=secret_keys.COGNITO_CLIENT_ID,
            AuthFlow="REFRESH_TOKEN_AUTH",
            AuthParameters={
                "REFRESH_TOKEN": refresh_token,
                "SECRET_HASH": secret_hash,
            },
        )

        auth_result = cognito_response.get("AuthenticationResult")

        if not auth_result:
            raise HTTPException(status_code=400, detail="User does not exist")

        access_token = auth_result.get("AccessToken")

        response.set_cookie(
            key="access_token",
            value=access_token,
            httponly=True,
            secure=True,
        )

        return {"message": "Refresh token successful"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Something went wrong. {e}")


@router.get("/me")
async def get_current_user(current_user=Depends(get_current_user)):
    return {
        "message": "Youre authenticated",
        "user": current_user,
    }
