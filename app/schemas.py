# app/schemas.py
from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional, List, Optional, Any


# User schemas
class UserBase(BaseModel):
    name: str
    email: str

class UserCreate(UserBase):
    password: str
    contact_number: str 

class UserLogin(BaseModel):
    email: str
    password: str

class User(BaseModel):
    id: int
    name: str
    email: str

    class Config:
        from_attributes = True

# Enrollment schema
class EnrollmentCreate(BaseModel):
    user_id: int
    course_id: int
    first_name: str
    last_name: str
    dob: date
    contact_number: Optional[str] = None
    address: Optional[str] = None

# Admin schemas
class AdminBase(BaseModel):
    name: str
    email: str

class AdminCreate(AdminBase):
    password: str
    contact_number: str

class AdminLogin(BaseModel):
    email: str
    password: str

class Admin(AdminBase):
    id: int

    class Config:
        from_attributes = True

# Course schemas
class CourseBase(BaseModel):
    title: str
    description: Optional[str] = None
    duration: Optional[str] = None

class CourseCreate(CourseBase):
    admin_id: Optional[int] = None

class Course(CourseBase):
    id: int
    created_at: Optional[datetime] = None
    admin_id: Optional[int] = None

    class Config:
        from_attributes = True


# --- SESSION ---
class SessionBase(BaseModel):
    course_id: int
    week: int
    contents: Optional[Any] = None   # JSON (video, text, code blocks)

class SessionCreate(SessionBase):
    pass

class Session(SessionBase):
    id: int
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


# --- QUIZ ---
class QuizBase(BaseModel):
    session_id: int
    question: str
    options: List[str]
    correct_answer: str

class QuizCreate(QuizBase):
    pass

class Quiz(QuizBase):
    id: int

    class Config:
        from_attributes = True


# --- PROGRESS ---
class UserProgressBase(BaseModel):
    user_id: int
    course_id: int
    session_id: int
    quiz_score: Optional[int] = None
    assessment_text: Optional[str] = None
    completed: bool = False

class UserProgressCreate(UserProgressBase):
    pass

class UserProgress(UserProgressBase):
    id: int
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True