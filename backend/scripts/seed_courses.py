"""Seed a realistic course catalogue.

Idempotent: courses that already exist (by code) are skipped.

Usage:
    PYTHONPATH=. .venv/Scripts/python.exe -m backend.scripts.seed_courses
"""

from decimal import Decimal

from backend.app.core.database import SessionLocal
from backend.app.models.course import Course


COURSES = [
    # code, title, description, total, theory, practical, course_type
    (
        "CS101",
        "Programming Fundamentals",
        "Introduction to algorithms, variables, control flow, functions and basic problem solving with a modern language.",
        "3.0", "2.0", "1.0", "Core",
    ),
    (
        "CS102",
        "Object-Oriented Programming",
        "Classes, objects, inheritance, polymorphism and design of reusable software components.",
        "3.0", "2.0", "1.0", "Core",
    ),
    (
        "CS201",
        "Data Structures and Algorithms",
        "Arrays, linked lists, stacks, queues, trees, graphs, sorting, searching and complexity analysis.",
        "3.0", "2.0", "1.0", "Core",
    ),
    (
        "CS202",
        "Database Systems",
        "Relational modelling, SQL, normalisation, transactions, indexes and database application design.",
        "3.0", "2.0", "1.0", "Core",
    ),
    (
        "CS203",
        "Computer Architecture",
        "Digital logic, instruction sets, memory hierarchy, pipelining and assembly-level programming.",
        "3.0", "2.0", "1.0", "Core",
    ),
    (
        "CS301",
        "Operating Systems",
        "Processes, threads, scheduling, memory management, file systems and concurrency.",
        "3.0", "2.0", "1.0", "Core",
    ),
    (
        "CS302",
        "Computer Networks",
        "OSI and TCP/IP models, routing, switching, transport protocols and network security basics.",
        "3.0", "2.0", "1.0", "Core",
    ),
    (
        "CS303",
        "Software Engineering",
        "Requirements, design, testing, version control and team delivery of software projects.",
        "3.0", "3.0", "0.0", "Core",
    ),
    (
        "CS304",
        "Web Application Development",
        "Frontend and backend development with HTTP APIs, sessions, forms and deployment.",
        "3.0", "2.0", "1.0", "Elective",
    ),
    (
        "CS305",
        "Artificial Intelligence",
        "Search, knowledge representation, reasoning and introductory machine learning concepts.",
        "3.0", "2.0", "1.0", "Elective",
    ),
    (
        "CS306",
        "Machine Learning",
        "Supervised and unsupervised learning, model evaluation, regression and classification.",
        "3.0", "2.0", "1.0", "Elective",
    ),
    (
        "CS307",
        "Cloud Computing",
        "Virtualisation, containers, cloud services, scalability and cost-aware deployment.",
        "3.0", "2.0", "1.0", "Elective",
    ),
    (
        "CS308",
        "Cyber Security",
        "Threat models, access control, cryptography, secure coding and incident response basics.",
        "3.0", "2.0", "1.0", "Elective",
    ),
    (
        "CS309",
        "Mobile Application Development",
        "Mobile user interfaces, local storage, network calls and app release workflow.",
        "3.0", "2.0", "1.0", "Elective",
    ),
    (
        "CS310",
        "Data Science and Analytics",
        "Data cleaning, exploratory analysis, visualisation and practical analytics workflows.",
        "3.0", "2.0", "1.0", "Elective",
    ),
    (
        "MA101",
        "Calculus I",
        "Limits, derivatives, integrals and applications to rates of change and optimisation.",
        "3.0", "3.0", "0.0", "Core",
    ),
    (
        "MA102",
        "Linear Algebra",
        "Vectors, matrices, linear systems, eigenvalues and their applications.",
        "3.0", "3.0", "0.0", "Core",
    ),
    (
        "MA201",
        "Discrete Mathematics",
        "Logic, sets, relations, counting, graphs and proofs for computer science.",
        "3.0", "3.0", "0.0", "Core",
    ),
    (
        "MA202",
        "Probability and Statistics",
        "Random variables, distributions, sampling, estimation and hypothesis testing.",
        "3.0", "3.0", "0.0", "Core",
    ),
    (
        "EN101",
        "English Composition",
        "Academic writing, clear paragraphs, summaries and technical communication.",
        "2.0", "2.0", "0.0", "Core",
    ),
    (
        "HU101",
        "Professional Ethics",
        "Ethical reasoning, responsibility, privacy and conduct in technology work.",
        "2.0", "2.0", "0.0", "Core",
    ),
    (
        "MG101",
        "Principles of Management",
        "Planning, organising, leading and controlling in modern organisations.",
        "3.0", "3.0", "0.0", "Core",
    ),
    (
        "MG201",
        "Project Management",
        "Scope, schedule, risk, quality and communication for software and engineering projects.",
        "3.0", "3.0", "0.0", "Elective",
    ),
    (
        "SE201",
        "Software Testing and Quality Assurance",
        "Unit, integration and acceptance testing, test design and quality metrics.",
        "3.0", "2.0", "1.0", "Elective",
    ),
    (
        "DS201",
        "Data Visualisation",
        "Charts, dashboards, colour, layout and storytelling with real data sets.",
        "3.0", "1.0", "2.0", "Elective",
    ),
]


def seed_courses() -> None:
    db = SessionLocal()

    created = 0
    skipped = 0

    try:
        existing_codes = {code for (code,) in db.query(Course.code).all()}

        for code, title, description, total, theory, practical, course_type in COURSES:
            if code in existing_codes:
                skipped += 1
                continue

            db.add(
                Course(
                    code=code,
                    title=title,
                    description=description,
                    credit_hours=Decimal(total),
                    theory_credit_hours=Decimal(theory),
                    practical_credit_hours=Decimal(practical),
                    course_type=course_type,
                    is_active=True,
                )
            )
            existing_codes.add(code)
            created += 1

        db.commit()

        print("Course seed completed!")
        print(f"New courses created: {created}")
        print(f"Existing courses skipped: {skipped}")
        print(f"Total courses in catalogue: {db.query(Course).count()}")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_courses()
