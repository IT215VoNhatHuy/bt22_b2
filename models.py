from database import Base
from sqlalchemy import Column, String, Integer

class Users(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    username = Column(String(150), nullable=False, unique=True)
    hashed_password = Column(String(100), nullable=False)
    role = Column(String(50), nullable=False) 