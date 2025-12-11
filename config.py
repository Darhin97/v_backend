from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()


class SecretKey(BaseSettings):
    COGNITO_CLIENT_ID: str = ""
    COGNITO_CLIENT_SECRET: str = ""
    REGION_NAME: str = ""


secret_keys = SecretKey()
