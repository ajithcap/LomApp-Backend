# filename: app/crud.py

from sqlalchemy.orm import Session
from . import models, schemas
from typing import List

# ===================== USERS / ADMINS =====================

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: schemas.UserCreate):
    db_user = models.User(
        name=user.name,
        email=user.email,
        password=user.password,
        contact_number=user.contact_number
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_admin_by_email(db: Session, email: str):
    return db.query(models.Admin).filter(models.Admin.email == email).first()

def create_admin(db: Session, admin: schemas.AdminCreate):
    db_admin = models.Admin(
        name=admin.name,
        email=admin.email,
        password=admin.password,
        contact_number=admin.contact_number
    )
    db.add(db_admin)
    db.commit()
    db.refresh(db_admin)
    return db_admin

# ===================== COURSES =====================

def get_courses(db: Session) -> List[models.Course]:
    return db.query(models.Course).all()

def get_course(db: Session, course_id: int) -> models.Course:
    return db.query(models.Course).filter(models.Course.id == course_id).first()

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

def get_available_courses(db: Session) -> List[models.Course]:
    return db.query(models.Course).all()


# ===================== ENROLLMENTS =====================

def create_enrollment(db: Session, enrollment: schemas.EnrollmentCreate):
    db_enroll = models.Enrollment(
        user_id=enrollment.user_id,
        course_id=enrollment.course_id,
        first_name=enrollment.first_name,
        last_name=enrollment.last_name,
        dob=enrollment.dob,
        contact_number=enrollment.contact_number,
        address=enrollment.address,
        gender=enrollment.gender,
        emergency_contact=enrollment.emergency_contact,
        prior_experience=enrollment.prior_experience,
        preferred_batch=enrollment.preferred_batch,
        study_mode=enrollment.study_mode,
        referral=enrollment.referral,
        terms=enrollment.terms
    )
    db.add(db_enroll)
    db.commit()
    db.refresh(db_enroll)
    return db_enroll

def check_enrollment(db: Session, user_id: int, course_id: int) -> bool:
    return db.query(models.Enrollment).filter(
        models.Enrollment.user_id == user_id,
        models.Enrollment.course_id == course_id
    ).first() is not None

def get_courses_taken_by_user(db: Session, user_id: int) -> List[int]:
    enrollments = db.query(models.Enrollment).filter(models.Enrollment.user_id == user_id).all()
    return [e.course_id for e in enrollments]

def get_courses_taught_by_admin(db: Session, admin_id: int) -> List[int]:
    courses = db.query(models.Course).filter(models.Course.admin_id == admin_id).all()
    return [c.id for c in courses]

# ===================== DASHBOARD METRICS =====================

def get_total_leads(db: Session) -> int:
    return db.query(models.User).count()

def get_overall_enrolled(db: Session) -> int:
    return db.query(models.Enrollment).count()

# ===================== SESSIONS =====================

def get_sessions_by_course(db: Session, course_id: int) -> List[models.Session]:
    return db.query(models.Session).filter(models.Session.course_id == course_id).all()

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

# ===================== QUIZZES =====================

def get_quizzes_by_session(db: Session, session_id: int) -> List[models.Quiz]:
    return db.query(models.Quiz).filter(models.Quiz.session_id == session_id).all()

def create_quiz(db: Session, quiz: schemas.QuizCreate):
    db_quiz = models.Quiz(
        session_id=quiz.session_id,
        question=quiz.question,
        type=quiz.type,
        options=quiz.options,
        answer=quiz.answer
    )
    db.add(db_quiz)
    db.commit()
    db.refresh(db_quiz)
    return db_quiz

# ===================== USER PROGRESS =====================

def get_user_progress(db: Session, user_id: int, course_id: int):
    return db.query(models.UserProgress).filter(
        models.UserProgress.user_id == user_id,
        models.UserProgress.course_id == course_id
    ).all()

def create_user_progress(db: Session, progress: schemas.UserProgressCreate):
    db_progress = models.UserProgress(
        user_id=progress.user_id,
        course_id=progress.course_id,
        session_id=progress.session_id,
        quiz_score=progress.quiz_score,
        assessment_text=progress.assessment_text,
        completed=progress.completed
    )
    db.add(db_progress)
    db.commit()
    db.refresh(db_progress)
    return db_progress
