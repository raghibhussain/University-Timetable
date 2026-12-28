
from datetime import time

from backend.app.core.database import SessionLocal
from backend.app.models.time_slot import TimeSlot


UNIVERSITY_START = time(8, 30)
PERIOD_DURATION_MINUTES = 60

WORKING_DAYS = range(6)

DAY_NAMES = {
    0: "Monday",
    1: "Tuesday",
    2: "Wednesday",
    3: "Thursday",
    4: "Friday",
    5: "Saturday",
}


def generate_time_slots():
    db = SessionLocal()

    created_count = 0
    existing_count = 0

    try:
        existing_slots = db.query(TimeSlot).all()

        existing_keys = {
            (slot.day_of_week, slot.start_time, slot.end_time)
            for slot in existing_slots
        }

        for day in WORKING_DAYS:
            for period in range(9):
                start_minutes = (
                    UNIVERSITY_START.hour * 60
                    + UNIVERSITY_START.minute
                    + period * PERIOD_DURATION_MINUTES
                )

                end_minutes = start_minutes + PERIOD_DURATION_MINUTES

                start_time = time(
                    start_minutes // 60,
                    start_minutes % 60
                )

                end_time = time(
                    end_minutes // 60,
                    end_minutes % 60
                )

                slot_key = (day, start_time, end_time)

                if slot_key in existing_keys:
                    existing_count += 1
                    continue

                slot = TimeSlot(
                    day_of_week=day,
                    label=f"Period {period + 1}",
                    start_time=start_time,
                    end_time=end_time,
                    is_active=True
                )

                db.add(slot)
                existing_keys.add(slot_key)
                created_count += 1

        db.commit()

        print("TimeSlot generation completed!")
        print(f"New slots created: {created_count}")
        print(f"Existing slots skipped: {existing_count}")
        print(f"Total expected slots: 54")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    generate_time_slots()
