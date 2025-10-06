# app/models.py
from sqlalchemy import (
    Column, Integer, String, ForeignKey, Date, DateTime, Text,
    Boolean, JSON, Float
)
from sqlalchemy.orm import relationship
from .database import Base
from datetime import datetime

# ---------------- USER MODELS ---------------- #
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    contact_number = Column(String, nullable=True)

    # Relationships
    enrollments = relationship("Enrollment", back_populates="user", cascade="all, delete-orphan")
    progress = relationship("UserProgress", back_populates="user", cascade="all, delete-orphan")


class Admin(Base):
    __tablename__ = "admins"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    contact_number = Column(String, nullable=True)
    role = Column(String, default="admin")
    created_at = Column(DateTime, default=datetime.utcnow)


# ---------------- COURSE MODEL ---------------- #
class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text)
    instructor = Column(String)
    duration = Column(String)
    fee = Column(Float)
    mode = Column(String)
    startDate = Column(String)
    seats = Column(Integer)
    language = Column(String)
    certificate = Column(Boolean, default=True)
    rating = Column(Float)
    image = Column(String)

    # Optional JSON fields
    syllabus = Column(JSON, nullable=True)
    prerequisites = Column(JSON, nullable=True)
    learningOutcomes = Column(JSON, nullable=True)
    reviews = Column(JSON, nullable=True)

    # Relationships
    sessions = relationship("Session", back_populates="course", cascade="all, delete-orphan")
    progress = relationship("UserProgress", back_populates="course", cascade="all, delete-orphan")
    enrollments = relationship("Enrollment", back_populates="course", cascade="all, delete-orphan")


# ---------------- ENROLLMENT MODEL ---------------- #
class Enrollment(Base):
    __tablename__ = "enrollments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    course_id = Column(Integer, ForeignKey("courses.id"))
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    dob = Column(Date, nullable=False)
    contact_number = Column(String, nullable=True)
    address = Column(String, nullable=True)
    gender = Column(String, nullable=True)
    emergency_contact = Column(String, nullable=True)
    prior_experience = Column(String, nullable=True)
    preferred_batch = Column(String, nullable=True)
    study_mode = Column(String, nullable=True)
    referral = Column(String, nullable=True)
    terms = Column(Boolean, default=False)

    user = relationship("User", back_populates="enrollments")
    course = relationship("Course", back_populates="enrollments")


# ------------------ SESSION ------------------ #
class Session(Base):
    __tablename__ = "sessions"
    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"))
    week = Column(Integer)
    contents = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    course = relationship("Course", back_populates="sessions")
    quizzes = relationship("Quiz", back_populates="session", cascade="all, delete-orphan")
    progress = relationship("UserProgress", back_populates="session", cascade="all, delete-orphan")


# ------------------ QUIZ ------------------ #
class Quiz(Base):
    __tablename__ = "quizzes"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"))
    question_text = Column(Text, nullable=False)
    type = Column(String(50), default="multiple_choice")
    options = Column(JSON, nullable=True)
    correct_answer = Column(Text, nullable=False)

    # Relationship back to session
    session = relationship("Session", back_populates="quizzes")


# ---------------- USER PROGRESS MODEL ---------------- #
class UserProgress(Base):
    __tablename__ = "user_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    course_id = Column(Integer, ForeignKey("courses.id"))
    session_id = Column(Integer, ForeignKey("sessions.id"))
    quiz_score = Column(Integer, nullable=True)
    assessment_text = Column(Text, nullable=True)
    completed = Column(Boolean, default=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="progress")
    course = relationship("Course", back_populates="progress")
    session = relationship("Session", back_populates="progress")
