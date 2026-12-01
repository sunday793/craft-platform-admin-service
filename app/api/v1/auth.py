from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session as DBSession

from app.core.config import settings
from app.core.deps import get_db
from app.core.security import create_access_token
from app.schemas.auth import LoginIn, RegisterIn, TokenOut, UserOut
from app.services.auth_service import authenticate_user, register_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=201)
def register(data: RegisterIn, db: DBSession = Depends(get_db)) -> UserOut:
    user = register_user(db, data)
    return UserOut.model_validate(user)


@router.post("/login", response_model=TokenOut)
def login(data: LoginIn, db: DBSession = Depends(get_db)) -> TokenOut:
    user = authenticate_user(db, data)
    token = create_access_token(user.id)
    return TokenOut(
        access_token=token,
        token_type="Bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )
