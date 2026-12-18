from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

import models
from database import get_db
from security import baca_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> models.User:
    user_id = baca_token(token)
    user = db.get(models.User, user_id) if user_id else None
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Belum login atau sesi sudah berakhir",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

def require_admin(
    saya: models.User = Depends(get_current_user),
) -> models.User:
    if saya.role != "admin":
        raise HTTPException(status_code=403, detail="Khusus admin")
    return saya
