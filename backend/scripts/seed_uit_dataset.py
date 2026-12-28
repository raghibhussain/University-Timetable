"""Seed the UIT University academic dataset (faculties, departments, programmes, curricula).

Teacher data from the dataset is not saved.

Idempotent: existing records (by code / title) are reused or skipped.
Courses that already exist in the catalogue with the same title are reused.
A curriculum entry is saved only when the dataset names the course and the semester.
Summary rows (for example "V-VI: advanced computing subjects") are not expanded.
Elective placeholders (for example "Elective I") are not saved as courses.

Usage:
    PYTHONPATH=. .venv/Scripts/python.exe -m backend.scripts.seed_uit_dataset
"""

import hashlib
import re
from decimal import Decimal

from backend.app.core.database import SessionLocal
from backend.app.models.course import Course
from backend.app.models.curriculum_course import CurriculumCourse
from backend.app.models.department import Department
from backend.app.models.faculty import Faculty
from backend.app.models.programme import Programme
from backend.app.models.programme_semester import ProgrammeSemester


FACULTIES = [
    ("FET", "Faculty of Engineering and Technology", "Departments of Electrical Engineering and Engineering Technology."),
    ("FCS", "Faculty of Computing Sciences", "Department of Computer Science."),
    ("FMSS", "Faculty of Management and Social Sciences", "Department of Management and Social Sciences."),
]

DEPARTMENTS = [
    ("EE", "Department of Electrical Engineering", "FET"),
    ("ET", "Department of Engineering Technology", "FET"),
    ("CS", "Department of Computer Science", "FCS"),
    ("MSS", "Department of Management and Social Sciences", "FMSS"),
]

# Each programme: code, name, department code, degree level, duration in semesters,
# list of semester numbers to create, and named courses per semester.
# Course entry: (code or None, title).
PROGRAMMES = [
    {
        "code": "UG-01",
        "name": "BS Computer Science",
        "department": "CS",
        "level": "Undergraduate",
        "duration": 8,
        "semesters": [1, 2, 3, 4, 5, 6, 7, 8],
        "curriculum": {
            1: [
                ("CSC-101", "Introduction to Computing"),
                ("CSC-102", "Programming Fundamentals"),
                ("ASC-116", "Applied Physics"),
                ("HSC-121", "Communication Skills"),
                ("HSC-102/103", "Islamic Studies/Ethics"),
            ],
            2: [
                ("CSC-103", "Object Oriented Programming"),
                ("CSC-108", "Discrete Structures"),
                ("CSC-110", "Digital Logic Design"),
                ("ASC-111", "Calculus & Analytical Geometry"),
                ("HSC-111", "English Composition & Comprehension"),
                ("HSC-105", "Pakistan Studies"),
            ],
            3: [
                (None, "Data Structures & Algorithms"),
                (None, "Computer Organization & Assembly Language"),
                (None, "Linear Algebra"),
                (None, "Technical & Business Writing"),
                (None, "Software Engineering Principles"),
            ],
            4: [
                (None, "Operating Systems"),
                (None, "Database Systems"),
            ],
            7: [
                (None, "Compiler Construction"),
                (None, "Technopreneurship"),
                (None, "Capstone Project I"),
            ],
            8: [
                (None, "Computing Professional Practices"),
                (None, "Capstone Project II"),
            ],
        },
    },
    {
        "code": "UG-02",
        "name": "BS Software Engineering",
        "department": "CS",
        "level": "Undergraduate",
        "duration": 8,
        "semesters": [1, 2, 3, 4, 5, 6, 7, 8],
        "curriculum": {
            1: [
                (None, "Introduction to Computing"),
                (None, "Programming Fundamentals"),
                (None, "Applied Physics"),
                (None, "Communication Skills"),
                (None, "Islamic Studies/Ethics"),
            ],
            2: [
                (None, "Object Oriented Programming"),
                (None, "Discrete Structures"),
                (None, "Digital Logic Design"),
                (None, "Calculus & Analytical Geometry"),
                (None, "English Composition & Comprehension"),
                (None, "Pakistan Studies"),
            ],
            3: [
                (None, "Data Structures & Algorithms"),
                (None, "Software Engineering Principles"),
                (None, "Computer Organization & Assembly Language"),
            ],
            7: [
                (None, "Capstone Project I"),
            ],
            8: [
                (None, "Professional Practices"),
                (None, "Capstone Project II"),
            ],
        },
    },
    {
        "code": "UG-03",
        "name": "BS Artificial Intelligence",
        "department": "CS",
        "level": "Undergraduate",
        "duration": 8,
        "semesters": [1, 2, 3, 4, 5, 6, 7, 8],
        "curriculum": {
            1: [
                (None, "Introduction to Computing"),
                (None, "Programming Fundamentals"),
                (None, "Applied Physics"),
                (None, "Communication Skills"),
                (None, "Islamic Studies/Ethics"),
            ],
            2: [
                (None, "Object Oriented Programming"),
                (None, "Discrete Structures"),
                (None, "Digital Logic Design"),
                (None, "Calculus & Analytical Geometry"),
                (None, "English Composition & Comprehension"),
                (None, "Ideology and Constitution of Pakistan"),
            ],
            3: [
                (None, "Data Structures & Algorithms"),
                (None, "Computer Organization & Assembly Language"),
                (None, "Linear Algebra"),
                (None, "Technical & Business Writing"),
                (None, "Software Engineering Principles"),
            ],
            4: [
                (None, "Operating Systems"),
                (None, "Database Systems"),
                (None, "Programming for AI"),
                (None, "Artificial Intelligence"),
                (None, "Multivariate Calculus"),
            ],
            5: [
                (None, "Computer Networks"),
                (None, "Machine Learning"),
                (None, "Probability & Statistics"),
                (None, "Knowledge Representation & Reasoning"),
            ],
            6: [
                (None, "Design & Analysis of Algorithms"),
                (None, "Parallel & Distributed Computing"),
                (None, "Information Security"),
                (None, "Artificial Neural Networks"),
            ],
            7: [
                (None, "Computer Vision"),
                (None, "Technopreneurship"),
                (None, "Capstone Project I"),
            ],
            8: [
                (None, "Computing Professional Practices"),
                (None, "Capstone Project II"),
            ],
        },
    },
    {
        "code": "UG-04",
        "name": "BS Data Science",
        "department": "CS",
        "level": "Undergraduate",
        "duration": 8,
        "semesters": [1, 2, 3, 4, 5, 6, 7, 8],
        "curriculum": {
            1: [
                (None, "Introduction to Computing"),
                (None, "Programming Fundamentals"),
                (None, "Applied Physics"),
                (None, "Communication Skills"),
                (None, "Islamic Studies/Ethics"),
            ],
            2: [
                (None, "Object Oriented Programming"),
                (None, "Discrete Structures"),
                (None, "Electronic Devices and Circuits"),
                (None, "Calculus & Analytical Geometry"),
                (None, "English Composition & Comprehension"),
                (None, "Ideology and Constitution of Pakistan"),
            ],
            3: [
                (None, "Data Structures & Algorithms"),
                (None, "Computer Organization & Assembly Language"),
                (None, "Linear Algebra"),
                (None, "Technical & Business Writing"),
                (None, "Software Engineering Principles"),
            ],
            4: [
                (None, "Operating Systems"),
                (None, "Database Systems"),
                (None, "Introduction to Data Science"),
                (None, "Artificial Intelligence"),
                (None, "Multivariate Calculus"),
            ],
            5: [
                (None, "Computer Networks"),
                (None, "Data Visualization"),
                (None, "Probability & Statistics"),
                (None, "Data Mining"),
            ],
            6: [
                (None, "Design & Analysis of Algorithms"),
                (None, "Parallel & Distributed Computing"),
                (None, "Information Security"),
                (None, "Data Warehouse & Business Intelligence"),
                (None, "Civics and Community Engagement"),
            ],
            7: [
                (None, "Technopreneurship"),
                (None, "Principles of Management"),
                (None, "Capstone Project I"),
                (None, "Advanced Statistics"),
            ],
            8: [
                (None, "Computing Professional Practices"),
                (None, "Capstone Project II"),
            ],
        },
    },
    {
        "code": "UG-05",
        "name": "BS Cyber Security",
        "department": "CS",
        "level": "Undergraduate",
        "duration": 8,
        "semesters": [],
        "curriculum": {},
        # Named specialization courses from the programme summary (no semester list given).
        "extra_courses": [
            (None, "Cryptography"),
            (None, "Network Security"),
            (None, "Ethical Hacking"),
            (None, "Digital Forensics"),
            (None, "Secure Software Development"),
        ],
    },
    {
        "code": "UG-06",
        "name": "BS Computer Networks and Security",
        "department": "CS",
        "level": "Undergraduate",
        "duration": 8,
        "semesters": [],
        "curriculum": {},
    },
    {
        "code": "UG-07",
        "name": "BE Electrical Engineering (Electronic)",
        "department": "EE",
        "level": "Undergraduate",
        "duration": 8,
        "semesters": [1, 2, 3, 4, 5, 6, 7, 8],
        "curriculum": {
            1: [
                (None, "Linear Circuit Analysis"),
                (None, "Applications of ICT"),
                (None, "Occupational Health & Safety"),
                (None, "English Composition"),
                (None, "Calculus & Analytical Geometry"),
                (None, "Applied Physics"),
            ],
            2: [
                (None, "Workshop Practice"),
                (None, "Computer Programming"),
                (None, "Electronic Devices & Circuits"),
                (None, "Differential Equations"),
                (None, "Islamic Studies/Ethics"),
                (None, "Communication Skills"),
            ],
            3: [
                (None, "Digital Logic Design"),
                (None, "Electrical Network Analysis"),
                (None, "Data Structures & Algorithms"),
                (None, "Complex Variables & Transforms"),
                (None, "Pakistan Studies"),
                (None, "Understanding of Holy Quran I"),
            ],
            4: [
                (None, "Basic Mechanical Engineering"),
                (None, "Signals & Systems"),
                (None, "Microprocessor Based Systems"),
                (None, "Engineering Drawing"),
                (None, "Probability Methods in Engineering"),
                (None, "Linear Algebra"),
            ],
            5: [
                (None, "Electrical Machines"),
                (None, "Electronic Circuit Design"),
                (None, "Instrumentation & Measurements"),
                (None, "Electromagnetic Field Theory"),
                (None, "Numerical Analysis"),
                (None, "Understanding of Holy Quran II"),
            ],
            6: [
                (None, "VLSI Design"),
                (None, "Integrated Electronics"),
                (None, "Power Electronics"),
                (None, "Linear Control Systems"),
                (None, "Professional Ethics"),
            ],
            7: [
                (None, "Communication Systems"),
                (None, "Introduction to Nanotechnology"),
                (None, "Technical & Business Writing"),
                (None, "Ideology & Constitution of Pakistan"),
                (None, "Final Year Design Project"),
            ],
            8: [
                (None, "Project Management"),
                (None, "Final Year Design Project"),
                (None, "Civics & Community Engagement"),
            ],
        },
    },
    {
        "code": "UG-08",
        "name": "BE Electrical Engineering (Power)",
        "department": "EE",
        "level": "Undergraduate",
        "duration": 8,
        "semesters": [1, 2, 3, 4, 5, 6, 7, 8],
        "curriculum": {},
    },
    {
        "code": "UG-09",
        "name": "BE Computer Systems",
        "department": "EE",
        "level": "Undergraduate",
        "duration": 8,
        "semesters": [1, 2, 3, 4, 5, 6, 7, 8],
        "curriculum": {
            1: [
                (None, "Linear Circuit Analysis"),
                (None, "Applications of ICT"),
                (None, "Occupational Health & Safety"),
                (None, "English Composition"),
                (None, "Calculus & Analytical Geometry"),
                (None, "Applied Physics"),
            ],
            2: [
                (None, "Workshop Practice"),
                (None, "Computer Programming"),
                (None, "Electronic Devices & Circuits"),
                (None, "Differential Equations"),
                (None, "Islamic Studies/Ethics"),
                (None, "Communication Skills"),
            ],
            3: [
                (None, "Digital Logic Design"),
                (None, "Data Structures & Algorithms"),
                (None, "Complex Variables & Transforms"),
                (None, "Electrical Network Analysis"),
                (None, "Pakistan Studies"),
                (None, "Understanding of Holy Quran I"),
            ],
            4: [
                (None, "Signals & Systems"),
                (None, "Engineering Drawing"),
                (None, "Object Oriented Programming"),
                (None, "Computer Architecture & Organization"),
                (None, "Probability Methods in Engineering"),
                (None, "Linear Algebra"),
            ],
            5: [
                (None, "Database Management System"),
                (None, "Operating Systems"),
                (None, "Computer Communication Networks"),
                (None, "Artificial Intelligence & Machine Learning"),
                (None, "Numerical Analysis"),
                (None, "Understanding of Holy Quran II"),
            ],
            6: [
                (None, "Cyber Security"),
                (None, "Data Warehousing & Data Mining"),
                (None, "Software Engineering"),
                (None, "Microprocessor Based Systems"),
                (None, "Digital Signal Processing"),
                (None, "Professional Ethics"),
            ],
            7: [
                (None, "Embedded Systems"),
                (None, "Digital Image Processing"),
                (None, "Technical & Business Writing"),
                (None, "Ideology & Constitution of Pakistan"),
                (None, "Final Year Design Project"),
            ],
            8: [
                (None, "Project Management"),
                (None, "Final Year Design Project"),
                (None, "Civics & Community Engagement"),
            ],
        },
    },
    {
        "code": "UG-10",
        "name": "BS Computer Engineering Technology",
        "department": "ET",
        "level": "Undergraduate",
        "duration": 8,
        "semesters": [1, 2, 3, 4, 5, 6, 7, 8],
        "curriculum": {
            1: [
                (None, "Functional English"),
                (None, "Electric Circuits"),
                (None, "Information and Communication Technologies"),
                (None, "Applied Physics"),
                (None, "Calculus and Analytical Geometry"),
                (None, "Islamic Studies/Ethics"),
            ],
            2: [
                (None, "Digital Logic Design"),
                (None, "Computer Programming"),
                (None, "Linear Algebra"),
                (None, "Communication Skills"),
                (None, "Pakistan Studies"),
            ],
        },
    },
    {
        "code": "UG-11",
        "name": "BS Software Engineering Technology",
        "department": "ET",
        "level": "Undergraduate",
        "duration": 8,
        "semesters": [],
        "curriculum": {},
    },
    {
        "code": "UG-12",
        "name": "BBA",
        "department": "MSS",
        "level": "Undergraduate",
        "duration": 8,
        "semesters": [1, 2, 3, 4, 5, 6, 7, 8],
        "curriculum": {
            1: [
                (None, "Oral Communication & Presentation Skills"),
                (None, "Business Mathematics"),
                (None, "Principles of Management"),
                (None, "Financial Accounting"),
                (None, "Introduction to Computer Applications"),
                (None, "Islamic Studies"),
            ],
            2: [
                (None, "English Writing Skills"),
                (None, "Business Statistics"),
                (None, "Introduction to Microeconomics"),
                (None, "Pakistan Studies"),
                (None, "Managerial Accounting"),
                (None, "Personal Effectiveness"),
            ],
            3: [
                (None, "Academic Writing"),
                (None, "Statistical Inference"),
                (None, "Introduction to Macroeconomics"),
                (None, "Principles of Marketing"),
                (None, "Introduction to Business Finance"),
                (None, "Introduction to Psychology"),
            ],
            4: [
                (None, "Business & Electronic Communication"),
                (None, "Critical Thinking"),
                (None, "Foundations of Human Behavior"),
                (None, "Financial Management"),
                (None, "Quantitative Techniques for Research"),
            ],
            5: [
                (None, "Marketing Management"),
                (None, "Community Service"),
                (None, "Human Resource Management"),
                (None, "Development Economics"),
                (None, "Foreign Language I"),
            ],
            6: [
                (None, "Entrepreneurship & Small Business Management"),
                (None, "Business Research Methods"),
                (None, "Operations Management"),
                (None, "Business Ethics"),
                (None, "Foreign Language II"),
            ],
            7: [
                (None, "Managerial Policy"),
                (None, "Project Management"),
                (None, "Organizational Behavior"),
                (None, "Experiential Knowledge I"),
            ],
            8: [
                (None, "Strategic Management"),
                (None, "Corporate & Business Law"),
                (None, "Supply Chain Management"),
                (None, "Experiential Knowledge II"),
            ],
        },
    },
    {
        "code": "UG-13",
        "name": "BS Accounting and Finance",
        "department": "MSS",
        "level": "Undergraduate",
        "duration": 8,
        "semesters": [1, 2, 3, 4, 5, 6, 7, 8],
        "curriculum": {
            1: [
                (None, "Principles of Accounting"),
                (None, "Functional English"),
                (None, "Introduction to Computer Applications"),
                (None, "Islamiat/Ethics"),
                (None, "Business Mathematics"),
            ],
            2: [
                (None, "Financial Accounting"),
                (None, "Principles of Microeconomics"),
                (None, "Business and Technical English Writing"),
                (None, "Business Statistics"),
                (None, "Pakistan Studies"),
            ],
            3: [
                (None, "Cost Accounting"),
                (None, "Principles of Macroeconomics"),
                (None, "Business Communication and Presentation Skills"),
                (None, "Islamic Banking and Finance"),
                (None, "Principles of Management"),
            ],
            4: [
                (None, "Managerial Accounting"),
                (None, "Sociology"),
                (None, "Financial Management"),
                (None, "Organizational Behavior"),
                (None, "Business Research Methods"),
                (None, "Principles of Marketing"),
            ],
            5: [
                (None, "Auditing & Assurance"),
                (None, "Environmental Studies"),
                (None, "Financial Institutions and Markets"),
                (None, "Business and Industrial Law"),
                (None, "Calculus and its Applications"),
                (None, "Human Behaviour"),
            ],
            6: [
                (None, "Taxation Management"),
                (None, "Financial Reporting Analysis"),
                (None, "Econometrics and its Applications"),
                (None, "Corporate Finance"),
                (None, "Fundamentals of Human Resource Management"),
                (None, "Banking Laws and Practices"),
            ],
            7: [
                (None, "Computer Applications in Accounting and Finance"),
            ],
            8: [
                (None, "Research Project/Thesis"),
            ],
        },
    },
    {
        "code": "GR-01",
        "name": "MS Computer Science",
        "department": "CS",
        "level": "Graduate",
        "duration": 3,
        "semesters": [1, 2, 3],
        "curriculum": {},
        # Core course examples from the programme record (no semester mapping given).
        "extra_courses": [
            ("CS-7001", "Advanced Theory of Computation"),
            ("CS-7002", "Advanced Operating Systems"),
            ("CS-7003", "Theory of Programming Languages"),
            ("CS-7004", "Advanced Analysis of Algorithms"),
            ("CS-7005", "Advanced Computer Architecture"),
        ],
    },
    {
        "code": "GR-02",
        "name": "MBA",
        "department": "MSS",
        "level": "Graduate",
        "duration": 4,
        "semesters": [1, 2, 3, 4],
        "curriculum": {
            1: [
                (None, "Financial Accounting"),
                (None, "Microeconomics"),
                (None, "Business Finance"),
                (None, "Professional Communication"),
                (None, "Inferential Statistics"),
                (None, "Fehm-e-Quran I"),
            ],
            2: [
                (None, "Cost & Managerial Accounting"),
                (None, "Financial Management"),
                (None, "Organizational Behavior & HRM"),
                (None, "Marketing Management"),
                (None, "Supply Chain Management"),
                (None, "Fehm-e-Quran II"),
            ],
            3: [
                (None, "Information Innovation & Technology"),
                (None, "Market Research"),
                (None, "Data Analysis and Modeling"),
                (None, "Macroeconomics and Global Economy"),
                (None, "Business Ethics & Legal Compliance"),
            ],
            4: [
                (None, "Islamic Finance"),
                (None, "Thesis"),
            ],
        },
    },
    {
        "code": "GR-03",
        "name": "MS Electrical Engineering",
        "department": "EE",
        "level": "Graduate",
        "duration": 3,
        "semesters": [1, 2, 3],
        "curriculum": {},
        "extra_courses": [
            ("ELE7020", "Probability & Random Processes"),
            ("ELE8033", "Advanced Digital Control Systems"),
            ("ELE7034", "Advanced Instrumentation"),
            ("ELE7036", "Industrial Control System Design"),
        ],
    },
    {
        "code": "GR-04",
        "name": "MS Communication and Network Engineering",
        "department": "EE",
        "level": "Graduate",
        "duration": 4,
        "semesters": [1, 2, 3, 4],
        "curriculum": {},
        "extra_courses": [
            ("ELE7020", "Probability & Random Processes"),
            ("CNE7001", "Advanced Wireless Communications"),
            ("CNE7002", "Digital Communication Theory"),
            ("CNE8003", "Advanced Computer Networks"),
        ],
    },
]


SPELLING_ALIASES = {
    "visualization": "visualisation",
    "behavior": "behaviour",
    "modeling": "modelling",
    "organization": "organisation",
    "organizational": "organisational",
}


def normalize_title(title: str) -> str:
    text = title.lower().replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", " ", text).strip()
    words = [SPELLING_ALIASES.get(word, word) for word in text.split()]
    return " ".join(words)


def generated_code(title: str) -> str:
    digest = hashlib.sha1(normalize_title(title).encode("utf-8")).hexdigest()[:10].upper()
    return f"UIT-{digest}"


def seed() -> None:
    db = SessionLocal()
    stats = {
        "faculties": 0,
        "departments": 0,
        "programmes": 0,
        "semesters": 0,
        "courses": 0,
        "curriculum": 0,
    }

    try:
        # Faculties
        faculties: dict[str, Faculty] = {f.code: f for f in db.query(Faculty).all()}
        for code, name, description in FACULTIES:
            if code not in faculties:
                faculty = Faculty(code=code, name=name, description=description, is_active=True)
                db.add(faculty)
                db.flush()
                faculties[code] = faculty
                stats["faculties"] += 1

        # Departments
        departments: dict[str, Department] = {d.code: d for d in db.query(Department).all()}
        for code, name, faculty_code in DEPARTMENTS:
            if code not in departments:
                department = Department(
                    code=code,
                    name=name,
                    faculty_id=faculties[faculty_code].id,
                    is_active=True,
                )
                db.add(department)
                db.flush()
                departments[code] = department
                stats["departments"] += 1

        # Course catalogue index: code -> Course, normalized title -> Course
        courses_by_code: dict[str, Course] = {c.code: c for c in db.query(Course).all()}
        courses_by_title: dict[str, Course] = {
            normalize_title(c.title): c for c in courses_by_code.values()
        }

        def get_or_create_course(code: str | None, title: str) -> Course:
            if code and code in courses_by_code:
                return courses_by_code[code]

            key = normalize_title(title)
            if key in courses_by_title:
                return courses_by_title[key]

            new_code = code or generated_code(title)
            if new_code in courses_by_code:
                return courses_by_code[new_code]

            course = Course(
                code=new_code,
                title=title,
                description=None,
                credit_hours=Decimal("3.0"),
                theory_credit_hours=Decimal("3.0"),
                practical_credit_hours=Decimal("0.0"),
                course_type="Core",
                is_active=True,
            )
            db.add(course)
            db.flush()
            courses_by_code[new_code] = course
            courses_by_title[key] = course
            stats["courses"] += 1
            return course

        programmes: dict[str, Programme] = {p.code: p for p in db.query(Programme).all()}

        for item in PROGRAMMES:
            programme = programmes.get(item["code"])
            if programme is None:
                programme = Programme(
                    code=item["code"],
                    name=item["name"],
                    department_id=departments[item["department"]].id,
                    degree_level=item["level"],
                    duration_semesters=item["duration"],
                    is_active=True,
                )
                db.add(programme)
                db.flush()
                programmes[item["code"]] = programme
                stats["programmes"] += 1

            semesters: dict[int, ProgrammeSemester] = {
                s.semester_number: s
                for s in db.query(ProgrammeSemester).filter(
                    ProgrammeSemester.programme_id == programme.id
                )
            }

            for number in item["semesters"]:
                if number not in semesters:
                    semester = ProgrammeSemester(
                        programme_id=programme.id,
                        semester_number=number,
                    )
                    db.add(semester)
                    db.flush()
                    semesters[number] = semester
                    stats["semesters"] += 1

            for semester_number, entries in item["curriculum"].items():
                semester = semesters[semester_number]
                existing_ids = {
                    cc.course_id
                    for cc in db.query(CurriculumCourse).filter(
                        CurriculumCourse.programme_semester_id == semester.id
                    )
                }
                for code, title in entries:
                    course = get_or_create_course(code, title)
                    if course.id in existing_ids:
                        continue
                    db.add(
                        CurriculumCourse(
                            programme_semester_id=semester.id,
                            course_id=course.id,
                            course_category="Core",
                            elective_group=None,
                        )
                    )
                    existing_ids.add(course.id)
                    stats["curriculum"] += 1

            for code, title in item.get("extra_courses", []):
                get_or_create_course(code, title)

        db.commit()

        print("UIT dataset seed completed!")
        print(f"New faculties: {stats['faculties']}")
        print(f"New departments: {stats['departments']}")
        print(f"New programmes: {stats['programmes']}")
        print(f"New programme semesters: {stats['semesters']}")
        print(f"New courses: {stats['courses']}")
        print(f"New curriculum course links: {stats['curriculum']}")
        print(f"Totals: faculties={db.query(Faculty).count()}, departments={db.query(Department).count()}, "
              f"programmes={db.query(Programme).count()}, semesters={db.query(ProgrammeSemester).count()}, "
              f"courses={db.query(Course).count()}, curriculum={db.query(CurriculumCourse).count()}")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
