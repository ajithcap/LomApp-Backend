# app/crud.py
from sqlalchemy.orm import Session
from . import models, schemas
from sqlalchemy import func

# ------------------ USERS ------------------ #
def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: schemas.UserCreate):
    db_user = models.User(
        name=user.name,
        email=user.email,
        password=user.password,
        contact_number=user.contact_number  # new field
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

# ------------------ ADMINS ------------------ #
def get_admin_by_email(db: Session, email: str):
    return db.query(models.Admin).filter(models.Admin.email == email).first()

def create_admin(db: Session, admin: schemas.AdminCreate):
    db_admin = models.Admin(
        name=admin.name,
        email=admin.email,
        password=admin.password,
        contact_number=admin.contact_number  # new field
    )
    db.add(db_admin)
    db.commit()
    db.refresh(db_admin)
    return db_admin
def login_admin(db: Session, email: str, password: str):
    admin = get_admin_by_email(db, email)
    if admin and admin.password == password:
        return admin
    return None

# ------------------ COURSES ------------------ #
def get_courses(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Course).offset(skip).limit(limit).all()

def create_course(db: Session, course: schemas.CourseCreate):
    db_course = models.Course(
        title=course.title,
        description=course.description,
        duration=course.duration,
        admin_id=course.admin_id
    )
    db.add(db_course)
    db.commit()
    db.refresh(db_course)
    return db_course

# ------------------ ENROLLMENTS ------------------ #
def create_enrollment(db: Session, enrollment: schemas.EnrollmentCreate):
    db_enrollment = models.Enrollment(
        user_id=enrollment.user_id,
        course_id=enrollment.course_id,
        first_name=enrollment.first_name,
        last_name=enrollment.last_name,
        dob=enrollment.dob,
        contact_number=enrollment.contact_number,
        address=enrollment.address
    )
    db.add(db_enrollment)
    db.commit()
    db.refresh(db_enrollment)
    return db_enrollment

# ------------------ DASHBOARD METRICS ------------------ #
def get_total_leads(db: Session):
    return db.query(func.count(models.User.id)).scalar()

def get_overall_enrolled(db: Session):
    return db.query(func.count(models.Enrollment.id)).scalar()

def get_courses_taken_by_user(db: Session, user_id: int):
    return db.query(func.count(models.Enrollment.course_id)).filter(models.Enrollment.user_id == user_id).scalar()

def get_courses_taught_by_admin(db: Session, admin_id: int):
    return db.query(func.count(models.Course.id)).filter(models.Course.admin_id == admin_id).scalar()

def get_available_courses(db: Session):
    return db.query(func.count(models.Course.id)).scalar()


# --- SESSIONS ---
def create_session(db: Session, session: schemas.SessionCreate):
    db_session = models.Session(
        course_id=session.course_id,
        week=session.week,
        contents=session.contents
    )
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    return db_session

def get_sessions_by_course(db: Session, course_id: int):
    return db.query(models.Session).filter(models.Session.course_id == course_id).all()


# --- QUIZZES ---
def create_quiz(db: Session, quiz: schemas.QuizCreate):
    db_quiz = models.Quiz(
        session_id=quiz.session_id,
        question=quiz.question,
        options=quiz.options,
        correct_answer=quiz.correct_answer
    )
    db.add(db_quiz)
    db.commit()
    db.refresh(db_quiz)
    return db_quiz

def get_quizzes_by_session(db: Session, session_id: int):
    return db.query(models.Quiz).filter(models.Quiz.session_id == session_id).all()


# --- USER PROGRESS ---
def save_progress(db: Session, progress: schemas.UserProgressCreate):
    db_progress = db.query(models.UserProgress).filter(
        models.UserProgress.user_id == progress.user_id,
        models.UserProgress.course_id == progress.course_id,
        models.UserProgress.session_id == progress.session_id
    ).first()

    if db_progress:
        db_progress.quiz_score = progress.quiz_score
        db_progress.assessment_text = progress.assessment_text
        db_progress.completed = progress.completed
    else:
        db_progress = models.UserProgress(**progress.dict())
        db.add(db_progress)

    db.commit()
    db.refresh(db_progress)
    return db_progress
