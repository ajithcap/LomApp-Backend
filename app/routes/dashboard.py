# app/routes/dashboard.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import database, models, schemas

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/metrics", response_model=schemas.DashboardMetrics)
def get_dashboard_metrics(role: str, user_id: int, db: Session = Depends(database.get_db)):
    # Total Leads = total students
    total_leads = db.query(models.User).filter(models.User.role == "student").count()

    # Overall Enrolled = total enrollments
    overall_enrolled = db.query(models.Enrollment).count()

    # Courses Taken
    if role == "admin":
        courses_taken = [c.id for c in db.query(models.Course).filter(models.Course.admin_id == user_id).all()]
    else:
        enrollments = db.query(models.Enrollment).filter(models.Enrollment.user_id == user_id).all()
        courses_taken = [e.course_id for e in enrollments]

    # Available Courses = all courses
    available_courses = [c.id for c in db.query(models.Course).all()]

    return {
        "total_leads": total_leads,
        "overall_enrolled": overall_enrolled,
        "courses_taken": courses_taken,
        "available_courses": available_courses
    }
