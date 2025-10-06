from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import crud, schemas

router = APIRouter(
    prefix="/enroll",
    tags=["Enrollment"]
)

# ---------------- CHECK ENROLLMENT ---------------- #
@router.get("/check/")
def check_enrollment_route(user_id: int, course_id: int, db: Session = Depends(get_db)):
    enrolled = crud.check_enrollment(db, user_id, course_id)  # use the existing function
    return {"enrolled": enrolled}
# ---------------- ENROLL USER ---------------- #
@router.post("/", response_model=schemas.EnrollmentResponse)
def enroll_user(enrollment: schemas.EnrollmentCreate, db: Session = Depends(get_db)):
    # Optional: check if already enrolled
    if crud.is_user_enrolled(db, enrollment.user_id, enrollment.course_id):
        raise HTTPException(status_code=400, detail="User already enrolled in this course")
    
    db_enrollment = crud.create_enrollment(db, enrollment)
    return {"message": "Enrollment successful", "enrollment_id": db_enrollment.id}
