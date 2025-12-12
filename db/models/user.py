from sqlalchemy import Column, Integer, Text

from db.base import Base


class User(Base):
    __tablename__ = "user"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(Text, nullable=False)
    email = Column(Text, unique=True, index=True, nullable=False)
    cognito_sub = Column(Text, nullable=False, unique=True, index=True)
