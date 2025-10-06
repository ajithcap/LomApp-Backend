# filename: app/seed_courses.py
import json
from sqlalchemy.orm import Session
from . import models
from .database import SessionLocal, engine

# Import Base to ensure models are created
models.Base.metadata.create_all(bind=engine)

def seed_courses():
    db: Session = SessionLocal()

    with open("app/course_data.json", "r", encoding="utf-8") as f:
        courses = json.load(f)

    for course in courses:
        existing = db.query(models.Course).filter_by(id=course["id"]).first()
        if not existing:
            db_course = models.Course(**course)
            db.add(db_course)

    db.commit()
    db.close()
    print("✅ Courses inserted successfully!")

if __name__ == "__main__":
    seed_courses()
