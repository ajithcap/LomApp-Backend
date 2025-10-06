from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from .. import models, schemas  # ✅ make sure schemas is imported

router = APIRouter()

# Get all sessions for a course
@router.get("/courses/{course_id}/sessions", response_model=List[schemas.SessionOut])
def get_sessions(course_id: int, db: Session = Depends(get_db)):
    sessions = db.query(models.Session).filter(models.Session.course_id == course_id).all()
    return sessions

# Get single session by session_id
@router.get("/sessions/{session_id}", response_model=schemas.SessionOut)
def get_session(session_id: int, db: Session = Depends(get_db)):
    session = db.query(models.Session).filter(models.Session.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session

# Get quizzes for a session
@router.get("/sessions/{session_id}/quizzes", response_model=List[schemas.QuizOut])
def get_quizzes(session_id: int, db: Session = Depends(get_db)):
    quizzes = db.query(models.Quiz).filter(models.Quiz.session_id == session_id).all()
    if not quizzes:
        raise HTTPException(status_code=404, detail="No quizzes found for this session")
    return quizzes