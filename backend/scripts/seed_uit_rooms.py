"""Seed rooms from the UIT University physical facilities dataset.

Includes:
- Computing / general-purpose labs (LAB-COMP-01 .. LAB-COMP-09)
- Specialist laboratories and workshop (LAB-EE-01 .. LAB-EE-09)
- Shared spaces from the room records (auditorium, cafeteria, library rooms)

Classrooms and other teaching rooms:
- Floor 1: Conference Room, Lecture Room, Quiet Room (QR)
- Floor 2: R-201 .. R-204
- Floor 3: R-301 .. R-304, Lecture Hall
- Floor 4: R-401 .. R-403

Excluded on purpose:
- Research laboratories (LAB-RES-MERL, LAB-RES-PQC)
- Library resource and zone records (collections, zones, book bank, etc.)
- Meeting areas aggregate (ROOM-MEETING-AGG), which has no individual room records.

The classroom aggregate (ROOM-CLASS-AGG) is replaced by the rooms below.

"NOT PUBLISHED" capacity values stay NULL. The workstation count of a
computing lab is stored in system_count, not in capacity.

Idempotent: an existing room with the same building and room number is kept.

Usage:
    PYTHONPATH=. .venv/Scripts/python.exe -m backend.scripts.seed_uit_rooms
"""

from backend.app.core.database import SessionLocal
from backend.app.models.room import Room


BUILDING = "UIT University"

TYPE_COMPUTING_LAB = "Computing / General-Purpose Lab"
TYPE_SPECIALIST_LAB = "Specialist Laboratory / Workshop"
TYPE_AUDITORIUM = "Auditorium"
TYPE_DINING = "Common / Dining Area"
TYPE_LIBRARY = "Library"
TYPE_INSTRUCTIONAL = "Instructional Room"
TYPE_CLASSROOM = "Classroom"
TYPE_LECTURE_ROOM = "Lecture Room"
TYPE_LECTURE_HALL = "Lecture Hall"
TYPE_CONFERENCE = "Conference Room"
TYPE_QUIET = "Quiet Room"

COMPUTING_CAPACITY_NOTE = "System count is workstation count, not certified room occupancy."
SPECIALIST_CAPACITY_NOTE = "Room capacity, benches, apparatus quantities and group size not published."


ROOMS = [
    # Computing / general-purpose labs
    {
        "room_number": "LAB-COMP-01",
        "name": "Computing Lab-1 (CL1)",
        "room_type": TYPE_COMPUTING_LAB,
        "system_count": 72,
        "description": "Computing / general-purpose lab.",
        "equipment": "Core i7 4th Gen; 8GB RAM; 512GB SSD + 500GB SATA HDD; 18.5-inch LCD",
        "other_facilities": "Projector; printer; sound system",
        "capacity_note": COMPUTING_CAPACITY_NOTE,
    },
    {
        "room_number": "LAB-COMP-02",
        "name": "Computing Lab-2 (CL2)",
        "room_type": TYPE_COMPUTING_LAB,
        "system_count": 50,
        "description": "Computing / general-purpose lab.",
        "equipment": "Core i5 11th Gen; 16GB RAM; 512GB SSD; 18.5-inch LCD",
        "other_facilities": "Projector; printer; sound system",
        "capacity_note": COMPUTING_CAPACITY_NOTE,
    },
    {
        "room_number": "LAB-COMP-03",
        "name": "Computing Lab-3 (CL3)",
        "room_type": TYPE_COMPUTING_LAB,
        "system_count": 57,
        "description": "Computing / general-purpose lab.",
        "equipment": "Core i7 4th Gen; 8GB RAM; 240GB SSD + 250GB SATA HDD; 18.5-inch LCD",
        "other_facilities": "Projector; printer; sound system",
        "capacity_note": COMPUTING_CAPACITY_NOTE,
    },
    {
        "room_number": "LAB-COMP-04",
        "name": "Computing Lab-4 (CL4)",
        "room_type": TYPE_COMPUTING_LAB,
        "system_count": 50,
        "description": "Computing / general-purpose lab.",
        "equipment": "Core i5 3rd Gen; 8GB RAM; 240GB SSD; 18.5-inch LCD",
        "other_facilities": "Projector; printer; sound system",
        "capacity_note": COMPUTING_CAPACITY_NOTE,
    },
    {
        "room_number": "LAB-COMP-05",
        "name": "Computing Lab-5 (CL5)",
        "room_type": TYPE_COMPUTING_LAB,
        "system_count": 30,
        "description": "Computing / general-purpose lab.",
        "equipment": "Core i5 11th Gen; 16GB RAM; 512GB SSD; 18.5-inch LCD",
        "other_facilities": "Projector; printer",
        "capacity_note": COMPUTING_CAPACITY_NOTE,
    },
    {
        "room_number": "LAB-COMP-06",
        "name": "Computing Lab-6 (CL6)",
        "room_type": TYPE_COMPUTING_LAB,
        "system_count": 48,
        "description": "Computing / general-purpose lab.",
        "equipment": "Core i7 6th Gen; 8GB RAM; 512GB SSD; 18.5-inch LCD",
        "other_facilities": "Projector",
        "capacity_note": COMPUTING_CAPACITY_NOTE,
    },
    {
        "room_number": "LAB-COMP-07",
        "name": "Computing Lab-7 (CL7)",
        "room_type": TYPE_COMPUTING_LAB,
        "system_count": 40,
        "description": "Computing / general-purpose lab.",
        "equipment": "Core i7 6th Gen; 8GB RAM; 512GB SSD; 18.5-inch LCD",
        "other_facilities": "Projector",
        "capacity_note": COMPUTING_CAPACITY_NOTE,
    },
    {
        "room_number": "LAB-COMP-08",
        "name": "General Purpose Lab (Lib Lab)",
        "room_type": TYPE_COMPUTING_LAB,
        "system_count": 37,
        "description": "Computing / general-purpose lab.",
        "equipment": "Core i5 3rd Gen; 8GB RAM; 250GB SATA; 18.5-inch LCD",
        "other_facilities": "Projector; printer",
        "capacity_note": COMPUTING_CAPACITY_NOTE,
    },
    {
        "room_number": "LAB-COMP-09",
        "name": "FYP Lab",
        "room_type": TYPE_COMPUTING_LAB,
        "system_count": 12,
        "description": "Computing / general-purpose lab for final year projects.",
        "equipment": "Core i5 3rd Gen; 8GB RAM; 500GB SATA HDD; 18.5-inch LCD",
        "other_facilities": "Not stated",
        "capacity_note": COMPUTING_CAPACITY_NOTE,
    },
    # Specialist laboratories and workshop
    {
        "room_number": "LAB-EE-01",
        "name": "Electronics Laboratory-I (EL-I)",
        "room_type": TYPE_SPECIALIST_LAB,
        "description": "Specialist laboratory for Electrical Network Analysis; Digital Logic Design.",
        "lab_in_charge": "Aftab Shaikh",
        "capacity_note": SPECIALIST_CAPACITY_NOTE,
    },
    {
        "room_number": "LAB-EE-02",
        "name": "Electronics Laboratory-II (EL-II)",
        "room_type": TYPE_SPECIALIST_LAB,
        "description": "Specialist laboratory for Industrial Electronics; Linear Control Systems; VLSI Design.",
        "lab_in_charge": "M Saleem Siddiqui",
        "capacity_note": SPECIALIST_CAPACITY_NOTE,
    },
    {
        "room_number": "LAB-EE-03",
        "name": "Electrical Machines and Drives (EM&D) Laboratory",
        "room_type": TYPE_SPECIALIST_LAB,
        "description": "Specialist laboratory for Electrical Machines; Power Electronics; Integrated Electronics.",
        "lab_in_charge": "Kashan Ahmed",
        "capacity_note": SPECIALIST_CAPACITY_NOTE,
    },
    {
        "room_number": "LAB-EE-04",
        "name": "Communication Systems (Comm Sys) Laboratory",
        "room_type": TYPE_SPECIALIST_LAB,
        "description": "Specialist laboratory for Communication Systems; Antennas; Wave Propagation; DSP.",
        "lab_in_charge": "M Farhan Akhtar",
        "capacity_note": SPECIALIST_CAPACITY_NOTE,
    },
    {
        "room_number": "LAB-EE-05",
        "name": "Electrical Engineering (EE) Laboratory",
        "room_type": TYPE_SPECIALIST_LAB,
        "description": "Specialist laboratory for Linear Circuit Analysis; Electronic Devices and Circuits; Instrumentation and Measurement.",
        "lab_in_charge": "Rizwan Naseem",
        "capacity_note": SPECIALIST_CAPACITY_NOTE,
    },
    {
        "room_number": "LAB-EE-06",
        "name": "Digital Systems (DS) Laboratory",
        "room_type": TYPE_SPECIALIST_LAB,
        "description": "Specialist laboratory for Microprocessor-based Systems; Embedded Systems.",
        "lab_in_charge": "Irfan Siddiqui",
        "capacity_note": SPECIALIST_CAPACITY_NOTE,
    },
    {
        "room_number": "LAB-EE-07",
        "name": "Power Engineering (PE) Laboratory",
        "room_type": TYPE_SPECIALIST_LAB,
        "description": "Specialist laboratory for power engineering: generation, transmission and distribution.",
        "lab_in_charge": "Irfan Ahmed Khan",
        "capacity_note": SPECIALIST_CAPACITY_NOTE,
    },
    {
        "room_number": "LAB-EE-08",
        "name": "Physics Laboratory",
        "room_type": TYPE_SPECIALIST_LAB,
        "description": "Specialist laboratory for Applied Physics practical work.",
        "lab_in_charge": "Mirza Shafaqat Baig",
        "capacity_note": SPECIALIST_CAPACITY_NOTE,
    },
    {
        "room_number": "LAB-EE-09",
        "name": "Workshop",
        "room_type": TYPE_SPECIALIST_LAB,
        "description": "Workshop Practice; fundamental technical skills.",
        "lab_in_charge": "Asad Pervaiz",
        "capacity_note": SPECIALIST_CAPACITY_NOTE,
    },
    # Shared spaces
    {
        "room_number": "ROOM-AUD-01",
        "name": "University Auditorium",
        "room_type": TYPE_AUDITORIUM,
        "capacity": 200,
        "description": "Purpose-built facility for conferences, seminars, workshops and student events.",
        "capacity_note": "Capacity explicitly stated as 200 students.",
    },
    {
        "room_number": "ROOM-CAF-01",
        "name": "Cafeteria",
        "room_type": TYPE_DINING,
        "description": "Meals and refreshments. Supervisory committee oversees management.",
        "capacity_note": "No seating or occupancy capacity published.",
    },
    {
        "room_number": "ROOM-LRC-01",
        "name": "Library & Learning Resource Centre",
        "room_type": TYPE_LIBRARY,
        "description": "Individual and collaborative study areas; multimedia resources; computer lab; resource centre.",
        "capacity_note": "No total seats, desks, floor area or concurrent-user capacity published.",
    },
    {
        "room_number": "ROOM-LRC-TUTOR",
        "name": "Library Tutorial Room / Resource Centre",
        "room_type": TYPE_INSTRUCTIONAL,
        "description": "Small-group and one-to-one instructional sessions.",
        "capacity_note": "No room size or occupancy published.",
    },
    # Floor 1 teaching and quiet rooms
    {
        "room_number": "Conference Room",
        "name": "Conference Room",
        "room_type": TYPE_CONFERENCE,
        "capacity": 20,
        "floor": 1,
    },
    {
        "room_number": "Lecture Room",
        "name": "Lecture Room",
        "room_type": TYPE_LECTURE_ROOM,
        "capacity": 20,
        "floor": 1,
    },
    {
        "room_number": "Quiet Room (QR)",
        "name": "Quiet Room (QR)",
        "room_type": TYPE_QUIET,
        "capacity": 20,
        "floor": 1,
    },
    # Floor 2 classrooms
    {"room_number": "R-201", "name": "R-201", "room_type": TYPE_CLASSROOM, "capacity": 60, "floor": 2},
    {"room_number": "R-202", "name": "R-202", "room_type": TYPE_CLASSROOM, "capacity": 60, "floor": 2},
    {"room_number": "R-203", "name": "R-203", "room_type": TYPE_CLASSROOM, "capacity": 60, "floor": 2},
    {"room_number": "R-204", "name": "R-204", "room_type": TYPE_CLASSROOM, "capacity": 60, "floor": 2},
    # Floor 3 classrooms and lecture hall
    {"room_number": "R-301", "name": "R-301", "room_type": TYPE_CLASSROOM, "capacity": 60, "floor": 3},
    {"room_number": "R-302", "name": "R-302", "room_type": TYPE_CLASSROOM, "capacity": 60, "floor": 3},
    {"room_number": "R-303", "name": "R-303", "room_type": TYPE_CLASSROOM, "capacity": 60, "floor": 3},
    {"room_number": "R-304", "name": "R-304", "room_type": TYPE_CLASSROOM, "capacity": 60, "floor": 3},
    {
        "room_number": "Lecture Hall",
        "name": "Lecture Hall",
        "room_type": TYPE_LECTURE_HALL,
        "capacity": 100,
        "floor": 3,
    },
    # Floor 4 classrooms
    {"room_number": "R-401", "name": "R-401", "room_type": TYPE_CLASSROOM, "capacity": 60, "floor": 4},
    {"room_number": "R-402", "name": "R-402", "room_type": TYPE_CLASSROOM, "capacity": 60, "floor": 4},
    {"room_number": "R-403", "name": "R-403", "room_type": TYPE_CLASSROOM, "capacity": 60, "floor": 4},
]


def seed_rooms() -> None:
    db = SessionLocal()
    created = 0
    skipped = 0

    try:
        existing_keys = {
            (building, room_number)
            for building, room_number in db.query(Room.building, Room.room_number).all()
        }

        for item in ROOMS:
            key = (BUILDING, item["room_number"])
            if key in existing_keys:
                skipped += 1
                continue

            db.add(
                Room(
                    building=BUILDING,
                    room_number=item["room_number"],
                    name=item.get("name"),
                    room_type=item["room_type"],
                    capacity=item.get("capacity"),
                    floor=item.get("floor"),
                    description=item.get("description"),
                    equipment=item.get("equipment"),
                    other_facilities=item.get("other_facilities"),
                    lab_in_charge=item.get("lab_in_charge"),
                    system_count=item.get("system_count"),
                    capacity_note=item.get("capacity_note"),
                    is_active=True,
                )
            )
            existing_keys.add(key)
            created += 1

        db.commit()

        print("UIT rooms seed completed!")
        print(f"New rooms created: {created}")
        print(f"Existing rooms skipped: {skipped}")
        print(f"Total rooms in database: {db.query(Room).count()}")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_rooms()
