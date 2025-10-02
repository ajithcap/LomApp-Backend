# app/main.py
from fastapi import FastAPI, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from . import models, schemas, crud, database
from .database import engine
from fastapi.middleware.cors import CORSMiddleware
import re
from .hashing import hash_password, verify_password

# ------------------ CREATE TABLES ------------------ #
models.Base.metadata.create_all(bind=engine)

# ------------------ APP INIT ------------------ #
app = FastAPI(title="LMS API")

# ------------------ CORS ------------------ #
# For development, allow all origins. In production, restrict this.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # ✅ allow all to avoid CORS issue
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------ DB DEPENDENCY ------------------ #
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ------------------ STUDENT REGISTRATION ------------------ #
@app.post("/register/")
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    if crud.get_user_by_email(db, user.email):
        raise HTTPException(status_code=400, detail="Email already registered")
    if not re.match(r"^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d]{6,}$", user.password):
        raise HTTPException(
            status_code=400,
            detail="Password must be 6+ characters with letters and numbers"
        )
    user.password = hash_password(user.password)
    created_user = crud.create_user(db, user)
    if not created_user:
        raise HTTPException(status_code=500, detail="Failed to create user")
    return {"message": "Registration successful", "user_id": created_user.id}

# ------------------ STUDENT LOGIN ------------------ #
@app.post("/login/")
def login_user(user: schemas.UserLogin, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, user.email)
    if not db_user or not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {
        "message": "Login successful",
        "user": {
            "id": db_user.id,
            "name": db_user.name,
            "email": db_user.email,
            "contact_number": db_user.contact_number,
            "role": "student"
        }
    }

# ------------------ ADMIN REGISTRATION ------------------ #
@app.post("/admin/register/")
def register_admin(admin: schemas.AdminCreate, db: Session = Depends(get_db)):
    if crud.get_admin_by_email(db, admin.email):
        raise HTTPException(status_code=400, detail="Admin email already registered")
    admin.password = hash_password(admin.password)
    created_admin = crud.create_admin(db, admin)
    if not created_admin:
        raise HTTPException(status_code=500, detail="Failed to create admin")
    return {"message": "Admin registration successful", "admin_id": created_admin.id}

# ------------------ ADMIN LOGIN ------------------ #
@app.post("/admin/login/")
def login_admin(admin: schemas.AdminLogin, db: Session = Depends(get_db)):
    db_admin = crud.get_admin_by_email(db, admin.email)
    if not db_admin or not verify_password(admin.password, db_admin.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {
        "message": "Login successful",
        "user": {
            "id": db_admin.id,
            "name": db_admin.name,
            "email": db_admin.email,
            "contact_number": db_admin.contact_number,
            "role": "admin"
        }
    }

# ------------------ ENROLLMENTS ------------------ #
@app.post("/enroll/", status_code=status.HTTP_201_CREATED)
def enroll_user(enrollment: schemas.EnrollmentCreate, db: Session = Depends(get_db)):
    user = crud.get_user(db, enrollment.user_id)
    course = db.query(models.Course).filter(models.Course.id == enrollment.course_id).first()

    if not user:
        raise HTTPException(status_code=400, detail="User not found")
    if not course:
        raise HTTPException(status_code=400, detail=f"Course {enrollment.course_id} not found")

    # 🚨 prevent duplicate enrollment
    existing = db.query(models.Enrollment).filter(
        models.Enrollment.user_id == enrollment.user_id,
        models.Enrollment.course_id == enrollment.course_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Already enrolled in this course")

    new_enrollment = crud.create_enrollment(db, enrollment)
    return {"message": "Enrollment successful", "enrollment_id": new_enrollment.id}

@app.get("/enroll/check/")
def check_enrollment(user_id: int = Query(...), course_id: int = Query(...), db: Session = Depends(get_db)):
    enrollment = db.query(models.Enrollment).filter(
        models.Enrollment.user_id == user_id,
        models.Enrollment.course_id == course_id
    ).first()
    return {"enrolled": bool(enrollment)}

@app.get("/enrollments/user/{user_id}")
def get_user_enrollments(user_id: int, db: Session = Depends(get_db)):
    enrollments = db.query(models.Enrollment).filter(models.Enrollment.user_id == user_id).all()
    return [e.course_id for e in enrollments]  # returns list of course IDs

# ------------------ DASHBOARD ------------------ #
@app.get("/dashboard/metrics/")
def dashboard_metrics(user_id: int = Query(...), role: str = Query(...), db: Session = Depends(get_db)):
    total_leads = crud.get_total_leads(db)
    overall_enrolled = crud.get_overall_enrolled(db)
    courses_taken = (
        crud.get_courses_taken_by_user(db, user_id)
        if role.lower() == "student"
        else crud.get_courses_taught_by_admin(db, user_id)
    )
    available_courses = crud.get_available_courses(db)
    return {
        "total_leads": total_leads,
        "overall_enrolled": overall_enrolled,
        "courses_taken": courses_taken,
        "available_courses": available_courses
    }

# ------------------ COURSES ------------------ #
@app.get("/courses/")
def get_courses(db: Session = Depends(get_db)):
    return crud.get_courses(db)

@app.post("/courses/")
def create_course(course: schemas.CourseCreate, db: Session = Depends(get_db)):
    return crud.create_course(db, course)

# ------------------ SESSIONS ------------------ #
@app.post("/sessions/")
def create_session(session: schemas.SessionCreate, db: Session = Depends(get_db)):
    return crud.create_session(db, session)

@app.get("/courses/{course_id}/sessions/")
def get_sessions(course_id: int, db: Session = Depends(get_db)):
    return crud.get_sessions_by_course(db, course_id)


# ------------------ QUIZZES ------------------ #
@app.post("/quizzes/")
def create_quiz(quiz: schemas.QuizCreate, db: Session = Depends(get_db)):
    return crud.create_quiz(db, quiz)

@app.get("/sessions/{session_id}/quizzes/")
def get_quizzes(session_id: int, db: Session = Depends(get_db)):
    return crud.get_quizzes_by_session(db, session_id)


# ------------------ USER PROGRESS ------------------ #
@app.post("/progress/")
def save_user_progress(progress: schemas.UserProgressCreate, db: Session = Depends(get_db)):
    return crud.save_progress(db, progress)


# ------------------ START SERVER ------------------ #
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
