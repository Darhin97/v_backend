import uuid

import boto3
from fastapi import APIRouter, HTTPException
from fastapi.params import Depends
from sqlalchemy.orm import Session

from config import secret_keys
from db.db import get_db
from db.middleware.auth_middleware import get_current_user
from db.models.video import Video
from pydantic_models.upload_models import UploadMetadata

router = APIRouter(tags=["upload"])

s3_client = boto3.client("s3", region_name=secret_keys.REGION_NAME)

@router.get('/url')
def get_presigned_url(user= Depends(get_current_user)):
    """require cookie in header
        example -> cookie value=[access_token=ea2152bc-553e-43b9-ae4d-631b918dca6f]
    """
    try:
        video_id= f"videos/{user['sub']}/{uuid.uuid4()}"
        response=s3_client.generate_presigned_url(
            "put_object",
            Params={
                "Bucket": secret_keys.AWS_RAW_VIDEO_BUCKET,
                "Key": video_id, #video-id -> should be the name on client side
                "ContentType": "video/mp4"
            }
        )
        return {
            "statusCode": 200,
            "url": response,
            "video_id": video_id
        }
    except Exception as e:
        raise  HTTPException(status_code=500, detail=f"Something went wrong. {e}")


@router.get('/url/thumbnail')
def get_presigned_url_thumbnail(user= Depends(get_current_user)):
    """require cookie in header
        example -> cookie value=[access_token=ea2152bc-553e-43b9-ae4d-631b918dca6f]
    """
    try:
        thumbnail_id= f"videos/{user['sub']}/{uuid.uuid4()}"
        response=s3_client.generate_presigned_url(
            "put_object",
            Params={
                "Bucket": secret_keys.AWS_THUMBNAIL_BUCKET,
                "Key": thumbnail_id, #video-id -> should be the name on client side
                "ContentType": "image/*"
            }
        )
        return {
            "statusCode": 200,
            "url": response,
            "thumbnail_id": thumbnail_id
        }
    except Exception as e:
        raise  HTTPException(status_code=500, detail=f"Something went wrong. {e}")


@router.post("/metadata")
def upload_metadata(metatdata: UploadMetadata,user= Depends(get_current_user), db: Session=Depends(get_db)):
    new_video= Video(
        id=metatdata.video_id,
        title=metatdata.title,
        description=metatdata.description,
        video_s3_key=metatdata.video_s3_key,
        visibility=metatdata.visibility,
        user_id=user["sub"]
    )
    db.add(new_video)
    db.commit()
    db.refresh(new_video)

    return new_video