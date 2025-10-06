# app/populate_sessions.py

import js2py # type: ignore
from app import models, database
from sqlalchemy.orm import Session

# --------- Helper to read JS course file and convert to Python dict ---------
def read_course_js(file_path):
    """
    Reads a JS file like javaCourse.js and returns a Python dict
    Assumes file has a single `const courseName = {...}; export default courseName;`
    """
    context = js2py.EvalJs()
    with open(file_path, "r", encoding="utf-8") as f:
        js_code = f.read()
        # Remove 'export default ...' line
        js_code = "\n".join([line for line in js_code.splitlines() if "export default" not in line])
        context.execute(js_code)
    
    # The course object will be the first variable declared
    # js2py vars are accessible via context.<varname>
    # Let's find the first variable in context.__dict__
    course_var = next((k for k in context.__dict__.keys() if k not in ["__builtins__", "Math", "console"]), None)
    if not course_var:
        raise ValueError(f"No course object found in {file_path}")
    
    return context.__dict__[course_var].to_dict()  # Convert js2py object to Python dict

# --------- Main Population Logic ---------
def main():
    db: Session = next(database.get_db())

    course_files = [
        "app/course_contents/reactCourse.js",
        "app/course_contents/javaCourse.js",
        "app/course_contents/pythonCourse.js"
    ]

    for file in course_files:
        course_data = read_course_js(file)
        course_id = course_data["id"]
        print(f"Populating sessions for Course ID {course_id}: {course_data['title']}")

        for week in course_data.get("syllabus", []):
            # Check if session already exists
            existing_session = db.query(models.Session).filter(
                models.Session.course_id == course_id,
                models.Session.week == week["week"]
            ).first()
            if existing_session:
                print(f"Session Week {week['week']} already exists. Skipping.")
                continue

            # Insert Session
            new_session = models.Session(
                course_id=course_id,
                week=week["week"],
                contents=week.get("topics", [])
            )
            db.add(new_session)
            db.commit()
            db.refresh(new_session)
            print(f"Added Session Week {week['week']}")

            # Insert Quizzes
            for q in week.get("quiz", []):
                new_quiz = models.Quiz(
                    session_id=new_session.id,
                    question=q["question"],
                    options=q.get("options", []),
                    correct_answer=q.get("answer", "")
                )
                db.add(new_quiz)

            # Insert Assessments
            for a in week.get("assessments", []):
                new_assessment = models.Assessment(
                    session_id=new_session.id,
                    question=a["question"]
                )
                db.add(new_assessment)

            db.commit()

    db.close()
    print("All courses and sessions populated successfully!")


if __name__ == "__main__":
    main()
