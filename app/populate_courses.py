# populate_courses.py
from app import database, models
from sqlalchemy.orm import Session

# Sample admin ID to assign courses to
ADMIN_ID = 1

# List of courses from your frontend courses.js
courses_to_insert = [
    {"id": 1, "title": "React for Beginners", "description": "Learn the basics of React.js and build your first app.", "duration": 6},
    {"id": 2, "title": "Java Fundamentals", "description": "Master core Java concepts including OOP and Collections.", "duration": 8},
    {"id": 3, "title": "Python for Data Science", "description": "Get started with Python, NumPy, and Pandas for data analysis.", "duration": 10},
    {"id": 4, "title": "Full-Stack Web Development", "description": "Build modern web apps using React, Node and PostgreSQL.", "duration": 12},
    {"id": 5, "title": "UI/UX Design Fundamentals", "description": "Learn design principles, Figma basics, and prototyping.", "duration": 5},
    {"id": 6, "title": "Data Structures & Algorithms", "description": "Core DS & Algo concepts for interviews and problem-solving.", "duration": 10},
    {"id": 7, "title": "Node.js & Express", "description": "Backend development with Node.js, Express and REST APIs.", "duration": 6},
    {"id": 8, "title": "SQL & PostgreSQL", "description": "Database design, queries, joins, and performance tuning.", "duration": 4},
    {"id": 9, "title": "Machine Learning Basics", "description": "Intro to ML algorithms, scikit-learn and model evaluation.", "duration": 8},
    {"id": 10, "title": "DevOps Essentials", "description": "CI/CD, Docker, and basic Kubernetes for deploying apps.", "duration": 6},
    {"id": 11, "title": "AWS Cloud Practitioner", "description": "Foundational AWS concepts and core services overview.", "duration": 4},
    {"id": 12, "title": "Mobile App Development (React Native)", "description": "Build cross-platform mobile apps using React Native.", "duration": 8},
    {"id": 13, "title": "Cybersecurity Basics", "description": "Fundamentals of securing applications and networks.", "duration": 6},
    {"id": 14, "title": "Blockchain Fundamentals", "description": "Introduction to blockchain, smart contracts and decentralization.", "duration": 6},
    {"id": 15, "title": "IoT for Beginners", "description": "Basics of sensors, microcontrollers and connecting devices.", "duration": 5},
]

# Open DB session
db: Session = next(database.get_db())

for course in courses_to_insert:
    existing = db.query(models.Course).filter(models.Course.id == course["id"]).first()
    if not existing:
        new_course = models.Course(
            id=course["id"],
            title=course["title"],
            description=course["description"],
            duration=course["duration"],
            admin_id=ADMIN_ID
        )
        db.add(new_course)
        print(f"Added course: {course['title']}")
    else:
        print(f"Course already exists: {course['title']}")

db.commit()
db.close()
print("All courses processed!")
