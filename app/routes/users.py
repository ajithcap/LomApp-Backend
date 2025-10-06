# filename: app/routes/users.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .. import models, schemas, database
from passlib.context import CryptContext

router = APIRouter(tags=["Users"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

# ------------------------------
# Student Registration
# ------------------------------
@router.post("/student/register", response_model=schemas.RegistrationResponse)
def student_register(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = models.User(
        name=user.name,
        email=user.email,
        contact_number=user.contact_number,
        password=get_password_hash(user.password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return schemas.RegistrationResponse(message="Registration successful", user_id=new_user.id)

# ------------------------------
# Student Login
# ------------------------------
@router.post("/student/login")
def student_login(user: schemas.UserLogin, db: Session = Depends(database.get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if not db_user or not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    return {"user": {
        "id": db_user.id,
        "name": db_user.name,
        "email": db_user.email,
        "contact_number": db_user.contact_number,
        "role": "student"
    }}

# ------------------------------
# Admin Registration
# ------------------------------
@router.post("/admin/register", response_model=schemas.RegistrationResponse)
def admin_register(admin: schemas.AdminCreate, db: Session = Depends(database.get_db)):
    db_admin = db.query(models.Admin).filter(models.Admin.email == admin.email).first()
    if db_admin:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_admin = models.Admin(
        name=admin.name,
        email=admin.email,
        contact_number=admin.contact_number,
        password=get_password_hash(admin.password)
    )
    db.add(new_admin)
    db.commit()
    db.refresh(new_admin)
    return schemas.RegistrationResponse(message="Admin registered successfully", admin_id=new_admin.id)

# ------------------------------
# Admin Login
# ------------------------------
@router.post("/admin/login")
def admin_login(admin: schemas.AdminLogin, db: Session = Depends(database.get_db)):
    db_admin = db.query(models.Admin).filter(models.Admin.email == admin.email).first()
    if not db_admin or not verify_password(admin.password, db_admin.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    return {"user": {
        "id": db_admin.id,
        "name": db_admin.name,
        "email": db_admin.email,
        "contact_number": db_admin.contact_number,
        "role": "admin"
    }}
