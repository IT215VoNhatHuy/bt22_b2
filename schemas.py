from pydantic import BaseModel, Field
from typing import Literal

class UserBase(BaseModel):
    username: str = Field(..., min_length=2)

class UserRegister(UserBase):
    password: str = Field(..., min_length=2)
    role: Literal["doctor", "pharmacist"]

class UserLogin(UserBase):
    password: str = Field(..., min_length=2)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class PrescriptionCreate(BaseModel):
    patient_name: str
    diagnosis: str
    medications: str