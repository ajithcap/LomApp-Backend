# filename: app/schemas.py

from pydantic import BaseModel, EmailStr
from datetime import datetime, date
from typing import Optional, List

# ====================================================================
# --- RESPONSE SCHEMAS (for FastAPI response_model) ---
# ====================================================================

# --- LOGIN/REGISTRATION RESPONSES ---
class UserDetail(BaseModel):
    id: int
    name: str
    email: EmailStr
    contact_number: Optional[str] = None
    role: str  # 'student' or 'admin'

    model_config = {"from_attributes": True}  # Pydantic V2 replacement for orm_mode

class RegistrationResponse(BaseModel):
    message: str
    user_id: Optional[int] = None
    admin_id: Optional[int] = None

class LoginResponse(BaseModel):
    message: str
    user: UserDetail

# --- ENROLLMENT RESPONSES ---
class EnrollmentResponse(BaseModel):
    message: str
    enrollment_id: int

class EnrollmentCheckResponse(BaseModel):
    enrolled: bool

# --- DASHBOARD METRICS ---
class DashboardMetrics(BaseModel):
    total_leads: int
    overall_enrolled: int
    courses_taken: List[int] = []
    available_courses: List[int] = []


# ====================================================================
# --- USER / ADMIN SCHEMAS (CRUD) ---
# ====================================================================

# User schemas
class UserBase(BaseModel):
    name: str
    email: EmailStr

class UserCreate(UserBase):
    password: str
    contact_number: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class User(UserBase):
    id: int
    contact_number: Optional[str] = None

    model_config = {"from_attributes": True}

# Admin schemas
class AdminBase(BaseModel):
    name: str
    email: EmailStr

class AdminCreate(AdminBase):
    password: str
    contact_number: Optional[str] = None

class AdminLogin(BaseModel):
    email: EmailStr
    password: str

class Admin(AdminBase):
    id: int
    contact_number: Optional[str] = None

    model_config = {"from_attributes": True}

# ====================================================================
# --- COURSE / ENROLLMENT SCHEMAS (CRUD) ---
# ====================================================================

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

    model_config = {"from_attributes": True}

class EnrollmentCreate(BaseModel):
    user_id: int
    course_id: int
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    dob: Optional[date] = None
    contact_number: Optional[str] = None
    address: Optional[str] = None
    gender: Optional[str] = None
    emergency_contact: Optional[str] = None
    prior_experience: Optional[str] = None
    preferred_batch: Optional[str] = None
    study_mode: Optional[str] = None
    referral: Optional[str] = None
    terms: Optional[bool] = False

# ====================================================================
# --- COURSE CONTENT SCHEMAS (SESSIONS, QUIZZES, ASSESSMENTS) ---
# ====================================================================

class SessionContents(BaseModel):
    topics: Optional[List[str]] = []
    quiz_id: Optional[int] = None
    assessment_id: Optional[int] = None

class SessionBase(BaseModel):
    course_id: int
    week: int
    contents: Optional[List[SessionContents]] = []

class SessionCreate(SessionBase):
    pass

class SessionOut(SessionBase):
    id: int
    created_at: Optional[datetime]

    model_config = {"from_attributes": True}

# Quiz schemas
class QuizBase(BaseModel):
    session_id: int
    question_text: str
    type: str = "multiple_choice"  # 'multiple_choice' or 'free_response'
    options: Optional[List[str]] = []  # list of options for multiple choice
    correct_answer: str

class QuizCreate(QuizBase):
    pass

class QuizOut(QuizBase):
    id: int

    model_config = {"from_attributes": True}  


# ====================================================================
# --- USER PROGRESS ---
# ====================================================================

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

    model_config = {"from_attributes": True}
