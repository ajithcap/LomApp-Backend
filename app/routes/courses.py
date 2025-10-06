# app/routes/courses.py
from fastapi import APIRouter, HTTPException
import json
from pathlib import Path
from ..schemas import Course  # ✅ Course imported

router = APIRouter(
    prefix="/courses",
    tags=["Courses"]
)

@router.get("/", response_model=list[Course])
def get_courses():
    file_path = Path(__file__).parent.parent / "courses_data.json"
    with open(file_path, encoding="utf-8") as f:
        courses = json.load(f)
    return courses

@router.get("/{course_id}", response_model=Course)  # ✅ use Course, not schemas.Course
def get_course(course_id: int):
    file_path = Path(__file__).parent.parent / "courses_data.json"
    with open(file_path, encoding="utf-8") as f:
        courses = json.load(f)
    for course in courses:
        if course["id"] == course_id:
            return course
    raise HTTPException(status_code=404, detail="Course not found")
