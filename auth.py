from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from security import buat_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["Auth"])


def cek_kredensial(
    db: Session, username: str, password: str
) -> models.User:
    stmt = select(models.User).where(models.User.username == username)
    user = db.scalars(stmt).first()
    if user is None or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=401,
            detail="Username atau password salah",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


@router.post(
    "/register",
    response_model=schemas.UserRead,
    status_code=201,
)
def register(data: schemas.RegisterIn, db: Session = Depends(get_db)):
    user = models.User(
        name=data.name,
        username=data.username,
        email=data.email,
        password_hash=hash_password(data.password),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409, detail="Username sudah dipakai"
        )
    db.refresh(user)
    return user


@router.post("/login", response_model=schemas.TokenOut)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = cek_kredensial(db, form.username, form.password)
    return schemas.TokenOut(access_token=buat_token(user.id))