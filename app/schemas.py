from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


# ----------- USUARIO -----------

class UsuarioCreate(BaseModel):
    full_name: str
    email: EmailStr
    contrasena: str
    role: str


class UserOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    role: str

    class Config:
        from_attributes = True  # <-- reemplaza orm_mode en Pydantic v2


class LoginData(BaseModel):
    email: EmailStr
    contrasena: str


# ----------- TOKEN -----------

class Token(BaseModel):
    access_token: str
    token_type: str

