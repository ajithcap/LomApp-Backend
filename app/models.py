# app/models.py
from sqlalchemy import Column, Integer, String, ForeignKey, Date, DateTime, Text, Boolean, JSON
from sqlalchemy.orm import relationship
from .database import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    contact_number = Column(String, nullable=True)  # new column

class Admin(Base):
    __tablename__ = "admins"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    contact_number = Column(String, nullable=True)  # new column
    role = Column(String, default="admin")
    created_at = Column(DateTime, default=datetime.utcnow)


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(String)
    duration = Column(Integer)
    admin_id = Column(Integer, ForeignKey("admins.id"))  # <- this is the column missing
    created_at = Column(DateTime, default=datetime.utcnow)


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
    terms = Column(Boolean, default=False)   # ✅ proper boolean
    

class Session(Base):
    __tablename__ = "sessions"
    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"))
    week = Column(Integer, nullable=False)
    contents = Column(JSON, nullable=True)  # store video/text/code blocks
    created_at = Column(DateTime, default=datetime.utcnow)

    course = relationship("Course", backref="sessions")


class Quiz(Base):
    __tablename__ = "quizzes"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"))
    question = Column(Text, nullable=False)
    options = Column(JSON, nullable=False)   # list of choices
    correct_answer = Column(String, nullable=False)

    session = relationship("Session", backref="quizzes")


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

    user = relationship("User", backref="progress")
    course = relationship("Course", backref="progress")
    session = relationship("Session", backref="progress")
