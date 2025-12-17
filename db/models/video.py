import enum

from sqlalchemy import Column, TEXT, ForeignKey, Enum

from db.base import Base


class VisibilityStatus(enum.Enum):
    PUBLIC = "PUBLIC"
    PRIVATE = "PRIVATE"
    UNLISTED = "UNLISTED"


class ProcessingStatus(enum.Enum):
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    IN_PROGRESS = "IN_PROGRESS"


class Video(Base):
    __tablename__ = "video"

    id = Column(TEXT, primary_key=True)
    title = Column(TEXT)
    description = Column(TEXT)
    user_id = Column(TEXT, ForeignKey("user.cognito_sub"))
    video_s3_key = Column(TEXT)
    visibility = Column(
        Enum(VisibilityStatus), nullable=False, default=VisibilityStatus.PRIVATE
    )
    is_processing = Column(
        Enum(ProcessingStatus), nullable=False, default=ProcessingStatus.IN_PROGRESS
    )

    def to_dict(self):
        result = {}
        for c in self.__table__.columns:
            value = getattr(self, c.name)
            if isinstance(value, enum.Enum):
                value = value.value
            result[c.name] = value
        return result
