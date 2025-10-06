# filename: app/main.py

from fastapi import FastAPI, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
import re
from typing import List

from .database import engine, get_db
from . import models, schemas, crud
from .routes import users, courses, dashboard, sessions, enrollments  # Import routers



from .hashing import hash_password, verify_password

# ------------------ CREATE TABLES ------------------ #
models.Base.metadata.create_all(bind=engine)

# ------------------ APP INIT ------------------ #
app = FastAPI(title="LMS API")

# ------------------ CORS ------------------ #
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,        # which origins are allowed
    allow_credentials=True,
    allow_methods=["*"],          # allow all methods (GET, POST, etc.)
    allow_headers=["*"],          # allow all headers
)

# Routers
app.include_router(users.router)
app.include_router(courses.router)
app.include_router(dashboard.router)
app.include_router(sessions.router)
app.include_router(enrollments.router)

# ------------------ STUDENT REGISTRATION ------------------ #
@app.post("/register/", response_model=schemas.RegistrationResponse)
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
    
    return {"message": "Registration successful", "user_id": created_user.id}


# ------------------ LOGIN ------------------ #
@app.post("/login/", response_model=schemas.LoginResponse)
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
            "role": "student"
        }
    }


# ------------------ DASHBOARD METRICS ------------------ #
@app.get("/dashboard/metrics/", response_model=schemas.DashboardMetrics)
def dashboard_metrics(user_id: int = Query(...), role: str = Query(...), db: Session = Depends(get_db)):
    total_leads = crud.get_total_leads(db)
    overall_enrolled = crud.get_overall_enrolled(db)

    if role.lower() == "student":
        courses_taken = crud.get_courses_taken_by_user(db, user_id)
    elif role.lower() == "admin":
        courses_taken = crud.get_courses_taught_by_admin(db, user_id)
    else:
        courses_taken = []

    available_courses = crud.get_available_courses(db)

    # Ensure they are lists
    courses_taken = courses_taken or []
    available_courses = available_courses or []

    return {
        "total_leads": total_leads,
        "overall_enrolled": overall_enrolled,
        "courses_taken": courses_taken,
        "available_courses": available_courses
    }


# ------------------ COURSES ------------------ #
@app.get("/courses/", response_model=List[schemas.Course])
def get_courses(db: Session = Depends(get_db)):
    return crud.get_courses(db)


@app.post("/courses/", response_model=schemas.Course)
def create_course(course: schemas.CourseCreate, db: Session = Depends(get_db)):
    return crud.create_course(db, course)


# ------------------ SESSIONS ------------------ #
@app.get("/courses/{course_id}/sessions/", response_model=List[schemas.SessionOut])
def get_sessions(course_id: int, db: Session = Depends(get_db)):
    sessions_list = crud.get_sessions_by_course(db, course_id)
    if not sessions_list:
        raise HTTPException(status_code=404, detail="Sessions not found for this course.")
    return sessions_list


@app.post("/sessions/", response_model=schemas.SessionOut)
def create_session(session: schemas.SessionCreate, db: Session = Depends(get_db)):
    return crud.create_session(db, session)




# ------------------ START SERVER ------------------ #
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
