# filename: seed_database.py

import json
import psycopg2
from decouple import config

# --- 1. Load Data ---
try:
    with open("courses_data.json", "r", encoding="utf-8") as f:
        COURSES_DATA = json.load(f)
    print("Successfully loaded course data.")
except FileNotFoundError:
    print("FATAL ERROR: 'courses_data.json' not found.")
    exit()
except json.JSONDecodeError as e:
    print(f"FATAL ERROR: Invalid JSON. Error: {e}")
    exit()

# --- 2. Database config ---
DATABASE_URL = config(
    "DATABASE_URL", default="postgresql://postgres:ajith123@localhost:5432/coursera_db"
)

def get_db_connection():
    return psycopg2.connect(DATABASE_URL)

def seed_database():
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        print("\nStarting database seeding...")

        # --- Clear existing content ---
        cursor.execute("TRUNCATE TABLE user_progress RESTART IDENTITY CASCADE;")
        cursor.execute("TRUNCATE TABLE quizzes RESTART IDENTITY CASCADE;")
        cursor.execute("TRUNCATE TABLE assessments RESTART IDENTITY CASCADE;")
        cursor.execute("TRUNCATE TABLE sessions RESTART IDENTITY CASCADE;")
        print("Existing content cleared.")

        session_count = 0
        quiz_count = 0
        assessment_count = 0

        for course in COURSES_DATA:
            course_id = course.get("id")
            if not course_id:
                continue

            syllabus = course.get("syllabus", [])
            for week_data in syllabus:
                week_number = week_data.get("week")
                if not week_number:
                    continue

                # --- Insert session first ---
                topics = week_data.get("topics", [])
                cursor.execute(
                    """
                    INSERT INTO sessions (course_id, week, contents, created_at)
                    VALUES (%s, %s, %s, NOW()) RETURNING id;
                    """,
                    (course_id, week_number, json.dumps({"topics": topics}))
                )
                session_id = cursor.fetchone()[0]
                session_count += 1

                quiz_ids = []
                assessment_ids = []

                # --- Insert quizzes ---
                for quiz in week_data.get("quiz", []):
                    cursor.execute(
                        """
                        INSERT INTO quizzes (session_id, question_text, type, options, correct_answer)
                        VALUES (%s, %s, %s, %s, %s) RETURNING id;
                        """,
                        (
                            session_id,
                            quiz.get("question"),
                            "multiple_choice",
                            json.dumps(quiz.get("options", [])),
                            quiz.get("answer")
                        )
                    )
                    quiz_id = cursor.fetchone()[0]
                    quiz_ids.append(quiz_id)
                    quiz_count += 1

                # --- Insert assessments ---
                for assessment in week_data.get("assessments", []):
                    cursor.execute(
                        """
                        INSERT INTO assessments (session_id, question)
                        VALUES (%s, %s) RETURNING id;
                        """,
                        (session_id, assessment.get("question"))
                    )
                    assessment_id = cursor.fetchone()[0]
                    assessment_ids.append(assessment_id)
                    assessment_count += 1

                # --- Update session.contents to include quiz_ids and assessment_ids ---
                cursor.execute(
                    """
                    UPDATE sessions
                    SET contents = %s
                    WHERE id = %s;
                    """,
                    (
                        json.dumps({
                            "topics": topics,
                            "quiz_ids": quiz_ids,
                            "assessment_ids": assessment_ids
                        }),
                        session_id
                    )
                )

        conn.commit()
        print("\nDatabase seeding complete! ✅")
        print(
            f"Stats: Courses={len(COURSES_DATA)}, Sessions={session_count}, "
            f"Quizzes={quiz_count}, Assessments={assessment_count}"
        )

    except (Exception, psycopg2.Error) as error:
        print(f"Error: {error}")
        if conn:
            conn.rollback()
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    seed_database()
