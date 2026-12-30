"""Seed the excluded parts of the UIT University dataset.

Adds:
- All 78 faculty-directory entries as Teacher records (department linked through
  department -> faculty).
- One linked Teacher user account per faculty member with a yopmail address
  built from the member's name (first.last@yopmail.com). Each account gets a
  random password and the full list is written to uit_faculty_accounts.csv in
  the project root (ignored by git).
- Academic calendar and semester conventions.
- Data quality / discrepancy notes.
- Source URLs.
- Curriculum notes for summary rows that were not expanded.
- Elective placeholder entries in the curriculum (course_type = Elective).

Idempotent: rerunning does not create duplicates and keeps existing passwords.

Usage:
    PYTHONPATH=. .venv/Scripts/python.exe -m backend.scripts.seed_uit_complete
"""

import csv
import re
import secrets
from pathlib import Path

from backend.app.core.config import PROJECT_ROOT
from backend.app.core.database import SessionLocal
from backend.app.core.password import hash_password
from backend.app.models.academic_calendar_rule import AcademicCalendarRule
from backend.app.models.course import Course
from backend.app.models.curriculum_course import CurriculumCourse
from backend.app.models.curriculum_note import CurriculumNote
from backend.app.models.data_quality_note import DataQualityNote
from backend.app.models.department import Department
from backend.app.models.programme import Programme
from backend.app.models.programme_semester import ProgrammeSemester
from backend.app.models.source_url import SourceUrl
from backend.app.models.teacher import Teacher
from backend.app.models.user_account import UserAccount
from backend.scripts.seed_uit_dataset import generated_code, normalize_title


# (department code, full name with titles, published designation)
FACULTY = [
    # Department of Electrical Engineering (FET)
    ("EE", "Dr. Engr. Syed Talha Ahsan", "Acting Dean FET / Associate Professor & Chairperson"),
    ("EE", "Prof. Engr. Dr. Muhammad Ghazanfarullah Khan", "Professor"),
    ("EE", "Engr. Syed Muhammad Zia Uddin", "Assistant Professor"),
    ("EE", "Engr. Dr. Babar Khan", "Assistant Professor"),
    ("EE", "Engr. Syeda Aimen Naseem", "Assistant Professor"),
    ("EE", "Engr. Muhammad Hammad Munami", "Assistant Professor"),
    ("EE", "Engr. Rabia Bilal", "Assistant Professor"),
    ("EE", "Engr. Rehan Ahmed Khan", "Assistant Professor"),
    ("EE", "Engr. Aurangzeb Ansari", "Assistant Professor"),
    ("EE", "Engr. Dr. Jibran Ali", "Assistant Professor"),
    ("EE", "Engr. Adiba Jaffar", "Assistant Professor"),
    ("EE", "Engr. Asif Hussain", "Assistant Professor"),
    ("EE", "Engr. Muhammad Waseem Zeeshan Ansari", "Assistant Professor"),
    ("EE", "Engr. Salman Jafri", "Senior Assistant Professor"),
    ("EE", "Engr. Asad Hussain", "Senior Lecturer"),
    ("EE", "Engr. Kashif Ali Arshad", "Senior Lecturer"),
    ("EE", "Engr. Afifa Rasheed", "Senior Lecturer"),
    # Department of Engineering Technology (FET)
    ("ET", "Prof. Engr. Dr. Vali Uddin", "Vice Chancellor"),
    ("ET", "Prof. Engr. Dr. Jawwad Ahmad", "Chairperson"),
    ("ET", "Engr. Dr. Rana Javed Masood", "Associate Professor"),
    ("ET", "Engr. Zahid Khurshid", "Senior Lecturer"),
    ("ET", "Engr. Bilal Iqbal", "Senior Lecturer"),
    ("ET", "Engr. Marium Ata", "Lecturer"),
    ("ET", "Engr. Bushra Aziz", "Lecturer"),
    ("ET", "Engr. Fizzah Sohail", "Lecturer"),
    ("ET", "Ms. Sidra Khatoon", "Lecturer"),
    ("ET", "Ms. Marium Masood", "Lecturer"),
    ("ET", "Ms. Ujala Aleem", "Lab Engineer"),
    # Department of Computer Science (FCS)
    ("CS", "Dr. Kashif Mehmood", "Professor and Dean"),
    ("CS", "Dr. Muhammad Wasim", "Associate Professor & Chairperson"),
    ("CS", "Dr. Syed Anwer Ali Zaidi", "Professor"),
    ("CS", "Dr. Adnan Ahmed Siddiqui", "Professor"),
    ("CS", "Dr. Syed Imran Jami", "Professor"),
    ("CS", "Dr. Shaukat Wasi", "Professor"),
    ("CS", "Mr. Syed Shomaail Mansoor Jafri", "Professor of Practice"),
    ("CS", "Mr. Mujeeb ur Rehman", "Professor of Practice"),
    ("CS", "Mr. Anees Ahmed", "Professor of Practice"),
    ("CS", "Engr. Usman Waheed", "Associate Professor of Practice"),
    ("CS", "Dr. Lubaid Ahmed", "Assistant Professor"),
    ("CS", "Engr. Dr. Fauzan Saeed", "Assistant Professor"),
    ("CS", "Mr. Zeeshan Saleem Khan", "Assistant Professor"),
    ("CS", "Engr. Dr. Farhan Ahmed Karim", "Assistant Professor"),
    ("CS", "Engr. Shaheer Ahmed", "Assistant Professor"),
    ("CS", "Engr. Dr. Mirza M. Farrukh Waheed Baig", "Assistant Professor"),
    ("CS", "Engr. Syed Muhammad Naveed Ul Haq", "Senior Lecturer"),
    ("CS", "Mr. Syed Adeel Ali", "Senior Lecturer"),
    ("CS", "Mr. Jawwad Ahmed Bhutta", "Senior Lecturer"),
    ("CS", "Mr. Muhammad Waqas Pasha", "Senior Lecturer"),
    ("CS", "Mr. Muhammad Asif Jamal", "Senior Lecturer"),
    ("CS", "Engr. Rabbia Zuberi", "Senior Lecturer"),
    ("CS", "Ms. Fatima Shakeel", "Senior Lecturer"),
    ("CS", "Ms. Rameen Anwar", "Lecturer"),
    ("CS", "Mr. Muhammad Timur", "Lecturer"),
    ("CS", "Ms. Amna Umer", "Lecturer"),
    ("CS", "Mr. Talha Ahmed", "Lecturer"),
    ("CS", "Ms. Laiba Mughal", "Lecturer"),
    ("CS", "Ms. Arifa Asim", "Lecturer"),
    ("CS", "Ms. Samra Hassan", "Lecturer"),
    ("CS", "Engr. Farhat Hasnain Naqvi", "Junior Lecturer"),
    ("CS", "Ms. Hafsa Sohaib", "Junior Lecturer"),
    ("CS", "Mr. Shayyan Hassan Baig", "Junior Lecturer"),
    ("CS", "Ms. Nazish Ajaz", "Junior Lecturer"),
    ("CS", "Mr. Abdul Rehman", "Junior Lecturer"),
    ("CS", "Ms. Hadiqa Mehdi", "Junior Lecturer"),
    # Department of Management and Social Sciences (FMSS)
    ("MSS", "Prof. Dr. Waqar Ahmed", "Dean Faculty of Management & Social Sciences"),
    ("MSS", "Dr. Nida Masoor", "Assistant Professor"),
    ("MSS", "Dr. Muhammad Usman Khalid", "Assistant Professor"),
    ("MSS", "Mr. Syed Hafeez ur Rahman", "Senior Lecturer"),
    ("MSS", "Mr. Syed Muhammad Anzar Alam", "Senior Lecturer"),
    ("MSS", "Mr. Amir Khan", "Senior Lecturer"),
    ("MSS", "Mr. Ismail Abbasi", "Senior Lecturer"),
    ("MSS", "Mr. Nasir Khan", "Senior Lecturer"),
    ("MSS", "Ms. Maria Syed", "Senior Lecturer"),
    ("MSS", "Ms. Urooj Mohsin", "Lecturer"),
    ("MSS", "Ms. Sameen Fatima Ansari", "Lecturer"),
    ("MSS", "Ms. Hafiza Marium Asif", "Lecturer"),
    ("MSS", "Ms. Aisha Naim", "Lecturer"),
    ("MSS", "Ms. Adra Subhan", "Lecturer"),
]

ACADEMIC_CALENDAR_RULES = [
    ("Fall semester", "14 teaching weeks + 2 examination weeks"),
    ("Spring semester", "14 teaching weeks + 2 examination weeks"),
    ("Summer semester", "8 weeks"),
    ("Typical undergraduate credit load", "Generally 15-18 credits per semester"),
    ("Medium of instruction", "English"),
    ("Lecture credit", "1 credit = 1 lecture hour per week"),
    ("Practical credit", "1 credit = 3 laboratory hours per week"),
    ("Summer semester use", "May be used for deficiencies and GPA improvement"),
]

# (programme code or None, item, note)
DATA_QUALITY_NOTES = [
    ("UG-13", "BS Accounting and Finance", "Programme webpage: 132 credit hours; 2025-26 prospectus reportedly: 136 credit hours."),
    ("UG-03", "BS Artificial Intelligence", "Programme overview: 141 credit hours; semester breakdown in preceding extraction: 138."),
    ("UG-04", "BS Data Science", "Programme overview: 140 credit hours; semester breakdown in preceding extraction: 137."),
    (None, "Faculty directories", "Names/designations may differ between current website and older prospectus."),
    (None, "Teacher-course assignments", "Faculty directory membership does not identify which teacher teaches which course in a given semester."),
    ("UG-05", "BS Cyber Security", "Programme focus and foundation summarized; full semester-by-semester course list was not transcribed."),
    ("UG-06", "BS Computer Networks and Security", "Programme identified; full semester-wise course list was not transcribed."),
    ("UG-11", "BS Software Engineering Technology", "Programme identified; full semester-wise course list was not transcribed."),
    ("UG-02", "BS Software Engineering", "Several semester ranges were summarized, not fully transcribed."),
    ("UG-08", "BE Electrical Engineering (Power)", "Later semesters summarized rather than transcribed course by course."),
    ("UG-10", "BS Computer Engineering Technology", "Only first-year course details were transcribed in the preceding extraction."),
]

SOURCE_URLS = [
    ("General", "University home page", "https://uitu.edu.pk/"),
    ("General", "Academic calendars", "https://uitu.edu.pk/academic-calendars/"),
    ("General", "Statutory bodies / Board of Studies", "https://uitu.edu.pk/statutory-bodies/#bos"),
    ("General", "Management team", "https://uitu.edu.pk/management-team/"),
    ("Faculty", "Electrical Engineering faculty", "https://uitu.edu.pk/faculty-members-electrical-engineering/"),
    ("Faculty", "Engineering Technology faculty", "https://uitu.edu.pk/faculty-members-engineering-technology/"),
    ("Faculty", "Computing Sciences faculty", "https://uitu.edu.pk/faculty-members-computing-sciences/"),
    ("Faculty", "Management and Social Sciences faculty", "https://uitu.edu.pk/faculty-of-management-and-social-sciences/department-of-management-and-social-sciences/faculty-of-department-of-management-and-social-sciences/"),
    ("Programme", "BS Computer Science", "https://uitu.edu.pk/rt-program/bs-computer-science/"),
    ("Programme", "BS Software Engineering", "https://uitu.edu.pk/rt-program/bs-software-engineering/"),
    ("Programme", "BS Artificial Intelligence", "https://uitu.edu.pk/rt-program/bs-artificial-intelligence/"),
    ("Programme", "BS Data Science", "https://uitu.edu.pk/rt-program/bs-data-science/"),
    ("Programme", "BS Cyber Security", "https://uitu.edu.pk/rt-program/bs-cyber-security/"),
    ("Programme", "MS Computer Science", "https://uitu.edu.pk/rt-program/ms-computer-science/"),
    ("Programme", "MBA", "https://uitu.edu.pk/rt-program/mba-master-of-business-administration/"),
    ("Programme", "BE Computer Systems", "https://uitu.edu.pk/rt-program/be-computer-systems/"),
    ("Programme", "MS Communication and Network Engineering", "https://uitu.edu.pk/rt-program/ms-communication-and-network-engineering/"),
    ("Programme", "BE Electrical Engineering (Electronic)", "https://uitu.edu.pk/rt-program/bachelor-of-be-electrical-electronic/"),
    ("Programme", "BE Electrical Engineering (Power)", "https://uitu.edu.pk/rt-program/be-electrical-power/"),
    ("Programme", "BS Computer Networks and Security", "https://uitu.edu.pk/rt-program/bs-computer-networks-and-security/"),
    ("Programme", "MS Electrical Engineering", "https://uitu.edu.pk/rt-program/ms-electrical-engineering/"),
]

# Summary rows from the dataset that were not expanded into named courses.
CURRICULUM_NOTES = {
    "UG-01": [
        ("IV", "computing electives and programme core courses"),
        ("V-VI", "Advanced computing subjects, networking, algorithms, security and domain electives"),
    ],
    "UG-02": [
        ("IV-VI", "Operating Systems; Database Systems; software engineering, computing and advanced technical subjects"),
        ("VII", "Advanced computing subjects, electives and Capstone Project I"),
        ("VIII", "Professional Practices, advanced electives and Capstone Project II"),
    ],
    "UG-05": [
        ("Foundation", "Shared computing foundation: programming, computing, mathematics, physics, communication and general education"),
        ("Specialization", "Cryptography; Network Security; Ethical Hacking; Digital Forensics; Secure Software Development; defensive strategies and digital infrastructure protection"),
    ],
    "UG-06": [
        ("Programme focus", "Computer networking; network administration; network security; related computing subjects"),
    ],
    "UG-08": [
        ("I-IV", "Electrical engineering foundation: Linear Circuit Analysis; Applications of ICT; Electronic Devices & Circuits; Differential Equations; Digital Logic Design; Electrical Network Analysis; Data Structures & Algorithms; Signals & Systems; Microprocessor Based Systems; Probability Methods in Engineering; Linear Algebra"),
        ("V-VIII", "Power engineering specialization; engineering electives; professional ethics; project management; final-year design project"),
    ],
    "UG-10": [
        ("Programme requirement", "Applied engineering technology curriculum; industrial training"),
    ],
    "UG-11": [
        ("Programme focus", "Applied software engineering; practical development skills; industry experience; industry semester"),
    ],
    "GR-01": [
        ("Specializations", "Computer Networks & Cloud Computing; Software Engineering and DevOps; AI & Data Science; Cybersecurity and Threat Intelligence"),
        ("Elective areas", "Machine learning; artificial neural networks; data warehousing; distributed databases; cybersecurity; cloud computing; advanced software architecture"),
    ],
    "GR-02": [
        ("Relevant pathway", "Different semester arrangement, exemptions and reduced initial course load"),
    ],
    "GR-03": [
        ("Coursework option", "10 courses x 3 credit hours"),
        ("Dissertation option", "8 courses x 3 credit hours + 6-credit-hour dissertation"),
        ("Core courses", "ELE7020 Probability & Random Processes; ELE8033 Advanced Digital Control Systems; ELE7034 Advanced Instrumentation; ELE7036 Industrial Control System Design"),
        ("Elective areas", "Research Methodology; Systems Engineering; Industrial Safety; Intelligent Systems; Mechatronics; Advanced Robotics; Advanced VLSI Techniques; Advanced Power Electronics; Advanced Electrical Machine Design"),
    ],
    "GR-04": [
        ("Core courses", "ELE7020 Probability & Random Processes; CNE7001 Advanced Wireless Communications; CNE7002 Digital Communication Theory; CNE8003 Advanced Computer Networks"),
        ("Elective areas", "Research Methodology; AI and Machine Learning; Telecommunication Network Operations; Network Security and Cryptography; Information and Coding Theory; Optical Fiber Communication Networks; Satellite Communication Systems; Advanced Digital Signal Processing; Advanced Mobile Communication Networks"),
    ],
}

# Elective placeholders per programme and semester (kept as Elective curriculum rows).
ELECTIVE_PLACEHOLDERS = {
    "UG-01": {7: ["Domain Electives III-IV", "Supporting Elective"], 8: ["Domain Electives V-VII"]},
    "UG-03": {
        5: ["AI Domain Electives I-II"],
        6: ["AI Domain Electives I-II"],
        7: ["AI Domain Electives III-IV", "Supporting Elective"],
        8: ["AI Domain Electives V-VII"],
    },
    "UG-04": {
        5: ["DS Domain Electives I-II"],
        6: ["DS Domain Elective III"],
        7: ["DS Domain Electives IV-V", "Supporting Elective"],
        8: ["DS Domain Electives VI-VII", "Supporting Elective"],
    },
    "UG-07": {7: ["Management Sciences Elective"], 8: ["Engineering Electives I-II", "Social Sciences Elective"]},
    "UG-09": {7: ["Management Sciences Elective"], 8: ["Engineering Electives I-II", "Social Sciences Elective"]},
    "UG-12": {5: ["Elective I"], 6: ["Elective II"], 7: ["Elective III"], 8: ["Elective IV"]},
    "UG-13": {
        7: ["Accounting Electives and Specializations", "Finance Electives and Specializations"],
        8: ["Accounting Specializations", "Finance Specializations"],
    },
    "GR-01": {
        1: ["Elective I or Research Methodology"],
        2: ["Elective II", "Elective III or Thesis/Dissertation I"],
        3: ["Elective IV or Thesis/Dissertation II", "Elective V/III", "Elective VI/IV"],
    },
    "GR-02": {3: ["Elective I"], 4: ["Electives II-IV"]},
}

TITLE_PREFIXES = re.compile(r"\b(Dr|Engr|Prof|Mr|Ms|Mrs)\.?\s+", re.IGNORECASE)

CREDENTIALS_FILE = Path(PROJECT_ROOT) / "uit_faculty_accounts.csv"


def strip_titles(full_name: str) -> str:
    previous = None
    text = full_name
    while previous != text:
        previous = text
        text = TITLE_PREFIXES.sub("", text, count=1).strip()
    return text


def yopmail_address(full_name: str, used: set[str]) -> str:
    name = strip_titles(full_name).lower()
    words = re.findall(r"[a-z0-9]+", name)
    local = ".".join(words)
    candidate = f"{local}@yopmail.com"
    suffix = 2
    while candidate in used:
        candidate = f"{local}{suffix}@yopmail.com"
        suffix += 1
    used.add(candidate)
    return candidate


def load_existing_passwords() -> dict[str, str]:
    passwords: dict[str, str] = {}
    if CREDENTIALS_FILE.exists():
        with CREDENTIALS_FILE.open(newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                if row.get("email") and row.get("password"):
                    passwords[row["email"]] = row["password"]
    return passwords


def yopmail_local(full_name: str) -> str:
    name = strip_titles(full_name).lower()
    return ".".join(re.findall(r"[a-z0-9]+", name))


def seed(db) -> None:
    stats = {
        "teachers": 0,
        "accounts": 0,
        "calendar_rules": 0,
        "data_quality_notes": 0,
        "source_urls": 0,
        "curriculum_notes": 0,
        "elective_links": 0,
        "elective_courses": 0,
    }
    try:
        _seed_faculty(db, stats)
        _seed_reference(db, stats)
        _seed_curriculum_extras(db, stats)
        db.commit()
    except Exception:
        db.rollback()
        raise


def _seed_faculty(db, stats: dict) -> None:
    departments = {d.code: d for d in db.query(Department).all()}
    teachers_by_email = {t.email: t for t in db.query(Teacher).all()}
    accounts_by_email = {u.email: u for u in db.query(UserAccount).all()}
    accounts_by_teacher = {u.teacher_id: u for u in accounts_by_email.values() if u.teacher_id}
    used_emails = set(teachers_by_email) | set(accounts_by_email)
    existing_passwords = load_existing_passwords()
    rows: list[dict] = []
    number = 0

    for dept_code, full_name, designation in FACULTY:
        number += 1
        local = yopmail_local(full_name)
        email = f"{local}@yopmail.com"
        teacher = teachers_by_email.get(email)

        # Add a number only when the address belongs to a different person.
        if (teacher is not None and teacher.full_name != full_name) or (
            teacher is None and email in used_emails
        ):
            suffix = 2
            while f"{local}{suffix}@yopmail.com" in used_emails:
                suffix += 1
            email = f"{local}{suffix}@yopmail.com"
        used_emails.add(email)

        employee_id = f"UIT-FAC-{number:03d}"

        if teacher is None:
            teacher = Teacher(
                employee_id=employee_id,
                full_name=full_name,
                email=email,
                designation=designation,
                department_id=departments[dept_code].id,
                is_active=True,
            )
            db.add(teacher)
            db.flush()
            teachers_by_email[email] = teacher
            stats["teachers"] += 1
        else:
            teacher.designation = designation
            teacher.department_id = departments[dept_code].id

        account = accounts_by_teacher.get(teacher.id) or accounts_by_email.get(email)
        password = existing_passwords.get(email, "")

        if account is None:
            password = secrets.token_urlsafe(9)
            account = UserAccount(
                email=email,
                role="Teacher",
                teacher_id=teacher.id,
                password_hash=hash_password(password),
                is_active=True,
            )
            db.add(account)
            db.flush()
            accounts_by_email[email] = account
            accounts_by_teacher[teacher.id] = account
            stats["accounts"] += 1
        else:
            account.role = "Teacher"
            account.teacher_id = teacher.id
            account.email = email
            if account.password_hash is None and not password:
                password = secrets.token_urlsafe(9)
                account.password_hash = hash_password(password)
            elif account.password_hash is not None and not password:
                password = "(existing account - password was set before)"

        rows.append(
            {
                "employee_id": employee_id,
                "full_name": full_name,
                "designation": designation,
                "department": departments[dept_code].name,
                "email": email,
                "password": password,
            }
        )

    if rows:
        with CREDENTIALS_FILE.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=["employee_id", "full_name", "designation", "department", "email", "password"],
            )
            writer.writeheader()
            writer.writerows(sorted(rows, key=lambda row: row["employee_id"]))
        print(f"Faculty accounts CSV written: {CREDENTIALS_FILE}")


def _seed_reference(db, stats: dict) -> None:
    existing_rules = {(r.component, r.rule) for r in db.query(AcademicCalendarRule).all()}
    for index, (component, rule) in enumerate(ACADEMIC_CALENDAR_RULES, start=1):
        if (component, rule) in existing_rules:
            continue
        db.add(AcademicCalendarRule(component=component, rule=rule, sort_order=index))
        existing_rules.add((component, rule))
        stats["calendar_rules"] += 1

    programmes = {p.code: p for p in db.query(Programme).all()}
    existing_notes = {(n.item, n.note) for n in db.query(DataQualityNote).all()}
    for code, item, note in DATA_QUALITY_NOTES:
        if (item, note) in existing_notes:
            continue
        programme = programmes.get(code) if code else None
        db.add(
            DataQualityNote(
                programme_id=programme.id if programme else None,
                item=item,
                note=note,
            )
        )
        existing_notes.add((item, note))
        stats["data_quality_notes"] += 1

    existing_urls = {(s.label, s.url) for s in db.query(SourceUrl).all()}
    for category, label, url in SOURCE_URLS:
        if (label, url) in existing_urls:
            continue
        db.add(SourceUrl(category=category, label=label, url=url))
        existing_urls.add((label, url))
        stats["source_urls"] += 1


def _seed_curriculum_extras(db, stats: dict) -> None:
    programmes = {p.code: p for p in db.query(Programme).all()}

    existing_note_keys = {
        (n.programme_id, n.semester_label, n.description)
        for n in db.query(CurriculumNote).all()
    }
    for code, entries in CURRICULUM_NOTES.items():
        programme = programmes.get(code)
        if programme is None:
            continue
        for label, description in entries:
            key = (programme.id, label, description)
            if key in existing_note_keys:
                continue
            db.add(
                CurriculumNote(
                    programme_id=programme.id,
                    semester_label=label,
                    description=description,
                )
            )
            existing_note_keys.add(key)
            stats["curriculum_notes"] += 1

    courses_by_title = {normalize_title(c.title): c for c in db.query(Course).all()}
    courses_by_code = {c.code: c for c in db.query(Course).all()}

    def get_or_create_elective(title: str) -> Course:
        key = normalize_title(title)
        if key in courses_by_title:
            return courses_by_title[key]

        code = generated_code(title)
        if code in courses_by_code:
            return courses_by_code[code]

        course = Course(
            code=code,
            title=title,
            description="Elective placeholder from the UIT dataset.",
            credit_hours=3.0,
            theory_credit_hours=3.0,
            practical_credit_hours=0.0,
            course_type="Elective",
            is_active=True,
        )
        db.add(course)
        db.flush()
        courses_by_title[key] = course
        courses_by_code[code] = course
        stats["elective_courses"] += 1
        return course

    for code, by_semester in ELECTIVE_PLACEHOLDERS.items():
        programme = programmes.get(code)
        if programme is None:
            continue
        semesters = {
            s.semester_number: s
            for s in db.query(ProgrammeSemester).filter(
                ProgrammeSemester.programme_id == programme.id
            )
        }
        for semester_number, titles in by_semester.items():
            semester = semesters.get(semester_number)
            if semester is None:
                continue
            existing_course_ids = {
                cc.course_id
                for cc in db.query(CurriculumCourse).filter(
                    CurriculumCourse.programme_semester_id == semester.id
                )
            }
            for title in titles:
                course = get_or_create_elective(title)
                if course.id in existing_course_ids:
                    continue
                db.add(
                    CurriculumCourse(
                        programme_semester_id=semester.id,
                        course_id=course.id,
                        course_category="Elective",
                        elective_group=title[:100],
                    )
                )
                existing_course_ids.add(course.id)
                stats["elective_links"] += 1


def main() -> None:
    db = SessionLocal()
    try:
        seed(db)
        print("UIT complete seed done!")
        print(f"Faculty directory entries in dataset: {len(FACULTY)}")
        print(f"Teachers total: {db.query(Teacher).count()}")
        print(f"Faculty accounts total: {db.query(UserAccount).filter(UserAccount.role == 'Teacher').count()}")
        print(f"Calendar rules: {db.query(AcademicCalendarRule).count()}")
        print(f"Data quality notes: {db.query(DataQualityNote).count()}")
        print(f"Source URLs: {db.query(SourceUrl).count()}")
        print(f"Curriculum notes: {db.query(CurriculumNote).count()}")
        print(f"Elective courses: {db.query(Course).filter(Course.course_type == 'Elective').count()}")
        print(f"Elective curriculum links: {db.query(CurriculumCourse).filter(CurriculumCourse.course_category == 'Elective').count()}")
        print(f"Courses total: {db.query(Course).count()}")
        print(f"Curriculum links total: {db.query(CurriculumCourse).count()}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
