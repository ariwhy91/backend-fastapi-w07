from sqlalchemy import delete, select 
  
import models 
from database import SessionLocal 
from v0 import md5 
  
AKUN = [ 
    ("V0 Budi", "v0_budi", "password123", "user"), 
    ("V0 Siti", "v0_siti", "sunshine", "user"), 
    ("V0 Admin", "v0_admin", "admin123", "admin"), 
] 
  
  
def isi_v0(): 
    db = SessionLocal() 
    try: 
        stmt = select(models.User).where( 
            models.User.username.startswith("v0_", autoescape=True) 
        ) 
        for lama in db.scalars(stmt).all(): 
            db.execute( 
                delete(models.Order).where( 
                    models.Order.user_id == lama.id 
                ) 
            ) 
            db.delete(lama) 
            db.commit()
        for nama, uname, sandi, role in AKUN: 
            user = models.User( 
                name=nama, 
                username=uname, 
                email=f"{uname}@v0.test", 
                saldo=500000, 
                role=role, 
                password_hash=md5(sandi), 
            ) 
            user.orders = [ 
                models.Order(produk="Kopi V0", jumlah=1, total=20000), 
                models.Order(produk="Teh V0", jumlah=2, total=30000), 
            ] 
            db.add(user) 
        db.commit() 
        print("Seed V0 selesai:", len(AKUN), "akun rentan") 
    finally: 
        db.close() 
  
  
if __name__ == "__main__": 
    isi_v0() 