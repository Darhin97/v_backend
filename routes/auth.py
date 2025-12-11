import boto3
from fastapi import APIRouter

from config import secret_keys
from helper.auth_helper import get_secret_hash
from pydantic_models.auth_models import SignupRequest

router = APIRouter(tags=["auth"])

# cognito client
cognito_client = boto3.client("cognito-idp", region_name=secret_keys.REGION_NAME)


@router.post("/signup")
async def signup_user(data: SignupRequest):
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

    return response
