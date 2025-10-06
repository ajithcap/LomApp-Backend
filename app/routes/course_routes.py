# app/routes/course_routes.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app import models, database

router = APIRouter()

@router.get("/courses/{course_id}/sessions/")
def get_course_sessions(course_id: int, db: Session = Depends(database.get_db)):
    sessions = db.query(models.Session).filter(models.Session.course_id == course_id).all()
    return sessions
