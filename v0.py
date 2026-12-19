"""V0 = versi SENGAJA RENTAN untuk latihan break-in. 
JANGAN dipakai di aplikasi sungguhan. Hapus sebelum commit.""" 
import hashlib 
from typing import Optional 
  
import jwt 
from fastapi import ( 
    APIRouter, 
    Cookie, 
    Depends, 
    Form, 
    Header, 
    HTTPException, 
    Response, 
) 
from pydantic import BaseModel, ConfigDict 
from sqlalchemy import select 
from sqlalchemy.exc import IntegrityError 
from sqlalchemy.orm import Session 
  
import models 
import schemas 
from database import get_db 
  
SECRET_V0 = "secret123"  # SENGAJA lemah 
  
router = APIRouter(prefix="/v0", tags=["V0 rentan (hanya latihan)"]) 
  
  
def md5(teks: str) -> str: 
    return hashlib.md5(teks.encode()).hexdigest() 
  
  
class RegisterV0(BaseModel): 
    name: str 
    username: str 
    email: str 
    password: str 
    role: str = "user" 
    saldo: int = 0 
  
  
class LoginV0(BaseModel): 
    username: str 
    password: str 
  
  
class UserBocor(BaseModel): 
    model_config = ConfigDict(from_attributes=True) 
  
    id: int 
    name: str 
    username: str 
    email: str 
    saldo: int 
    role: str 
    password_hash: str 
  
  
def buat_token_v0(user: models.User) -> str: 
    klaim = {"sub": str(user.id), "role": user.role} 
    return jwt.encode(klaim, SECRET_V0, algorithm="HS256") 
  
  
def klaim_dari_token(token: Optional[str]) -> dict: 
    try: 
        return jwt.decode(token or "", SECRET_V0, algorithms=["HS256"]) 
    except jwt.InvalidTokenError: 
        raise HTTPException(status_code=401, detail="Token tidak valid") 
  
  
def pengguna_v0(authorization: Optional[str] = Header(default=None)): 
    token = (authorization or "").removeprefix("Bearer ") 
    return klaim_dari_token(token) 
  
  
@router.post("/register", response_model=UserBocor, status_code=201) 
def register_v0(data: RegisterV0, db: Session = Depends(get_db)): 
    user = models.User( 
        name=data.name, 
        username=data.username, 
        email=data.email, 
        saldo=data.saldo, 
        role=data.role, 
        password_hash=md5(data.password), 
    ) 
    db.add(user) 
    try: 
        db.commit() 
    except IntegrityError: 
        db.rollback() 
        raise HTTPException(status_code=409, detail="Username dipakai") 
    db.refresh(user) 
    return user 
  
  
@router.post("/login") 
def login_v0(data: LoginV0, db: Session = Depends(get_db)): 
    stmt = select(models.User).where( 
        models.User.username == data.username 
    ) 
    user = db.scalars(stmt).first() 
    if user is None: 
        raise HTTPException( 
            status_code=404, detail="Username tidak ditemukan" 
        ) 
    if user.password_hash != md5(data.password): 
        raise HTTPException(status_code=401, detail="Password salah") 
    return {"access_token": buat_token_v0(user)} 
  
  
@router.get("/users/{user_id}", response_model=UserBocor) 
def baca_user_v0(user_id: int, db: Session = Depends(get_db)): 
    user = db.get(models.User, user_id) 
    if user is None: 
        raise HTTPException(status_code=404, detail="Tidak ada") 
    return user 
  
  
@router.get("/orders/{order_id}", response_model=schemas.OrderRead) 
def baca_order_v0( 
    order_id: int, 
    klaim: dict = Depends(pengguna_v0), 
    db: Session = Depends(get_db), 
): 
    order = db.get(models.Order, order_id) 
    if order is None: 
        raise HTTPException(status_code=404, detail="Tidak ada") 
    return order 
  
  
@router.get("/admin/orders", response_model=list[schemas.OrderRead]) 
def semua_order_v0( 
    klaim: dict = Depends(pengguna_v0), db: Session = Depends(get_db) 
): 
    if klaim.get("role") != "admin": 
        raise HTTPException(status_code=403, detail="Khusus admin") 
    return db.scalars(select(models.Order)).all() 
  
  
@router.post("/login-cookie") 
def login_cookie_v0( 
    response: Response, 
    username: str = Form(), 
    password: str = Form(), 
    db: Session = Depends(get_db), 
): 
    stmt = select(models.User).where(models.User.username == username) 
    user = db.scalars(stmt).first() 
    if user is None or user.password_hash != md5(password): 
        raise HTTPException(status_code=401, detail="Login gagal") 
    response.set_cookie( 
        "sesi", 
        buat_token_v0(user), 
        httponly=True, 
        samesite="none", 
        secure=True, 
    ) 
    return {"pesan": "Login berhasil, cookie sesi dipasang"} 
  
  
@router.post("/saldo/kirim") 
def kirim_saldo_v0( 
    ke_username: str = Form(), 
    jumlah: int = Form(), 
    sesi: Optional[str] = Cookie(default=None), 
    db: Session = Depends(get_db), 
): 
    klaim = klaim_dari_token(sesi) 
    pengirim = db.get(models.User, int(klaim["sub"])) 
    stmt = select(models.User).where(models.User.username == ke_username) 
    penerima = db.scalars(stmt).first() 
    if pengirim is None or penerima is None: 
        raise HTTPException(status_code=404, detail="Tidak ada") 
    pengirim.saldo -= jumlah 
    penerima.saldo += jumlah 
    db.commit() 
    return {"pesan": f"Terkirim {jumlah} ke {ke_username}"}