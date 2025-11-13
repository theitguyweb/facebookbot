from .database import Base, engine, SessionLocal
from .models import User
from .auth import get_password_hash

def init():
    Base.metadata.create_all(bind=engine)

def create_admin(name: str, email: str, password: str):
    db = SessionLocal()
    u = db.query(User).filter(User.email == email).first()
    if u:
        db.close()
        return False
    admin = User(name=name, email=email, password_hash=get_password_hash(password), role="ADMIN")
    db.add(admin)
    db.commit()
    db.close()
    return True

if __name__ == "__main__":
    init()