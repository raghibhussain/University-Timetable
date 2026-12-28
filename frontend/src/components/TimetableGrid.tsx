"use client";

import { DAY_SHORT, courseColor, formatTimeRange, todayDayIndex } from "@/utils/format";
import type { MySession, Role } from "@/types/api";
import { EmptyState } from "@/components/ui";

interface TimetableGridProps {
  sessions: MySession[];
  role: Role;
}

interface SlotRow {
  key: string;
  start: string;
  end: string;
}

/** Weekly timetable grid (Monday–Saturday) built from the user's own sessions. */
export default function TimetableGrid({ sessions, role }: TimetableGridProps) {
  if (sessions.length === 0) {
    return (
      <EmptyState
        icon="🗓️"
        title="No scheduled classes"
        hint={
          role === "Admin"
            ? "Add sessions to this timetable to see them here."
            : "Your classes appear here after the timetable is published."
        }
      />
    );
  }

  const dayOrder = [0, 1, 2, 3, 4, 5];
  const slotMap = new Map<string, SlotRow>();

  for (const session of sessions) {
    const start = session.start_time.slice(0, 5);
    const end = session.end_time.slice(0, 5);
    const key = `${start}-${end}`;
    if (!slotMap.has(key)) slotMap.set(key, { key, start, end });
  }

  const slots = Array.from(slotMap.values()).sort((a, b) => a.start.localeCompare(b.start));
  const today = todayDayIndex();

  return (
    <div className="timetable-scroll">
      <div className="timetable-grid" style={{ gridTemplateRows: `auto repeat(${slots.length}, minmax(72px, auto))` }}>
        <div className="tt-head">Time</div>
        {dayOrder.map((day) => (
          <div key={day} className={`tt-head${day === today ? " today" : ""}`}>
            {DAY_SHORT[day]}
          </div>
        ))}

        {slots.map((slot) => (
          <div key={slot.key} style={{ display: "contents" }}>
            <div className="tt-time">
              <span>{slot.start}</span>
              <span style={{ opacity: 0.6 }}>to</span>
              <span>{slot.end}</span>
            </div>
            {dayOrder.map((day) => {
              const cellSessions = sessions.filter(
                (session) =>
                  session.day_of_week === day &&
                  session.start_time.slice(0, 5) === slot.start &&
                  session.end_time.slice(0, 5) === slot.end,
              );

              return (
                <div key={`${slot.key}-${day}`} className="tt-cell">
                  {cellSessions.map((session) => {
                    const color = courseColor(session.course_code);
                    const location = [session.room_building, session.room_name].filter(Boolean).join(" ");
                    const metaParts = [
                      location || "Room TBA",
                      role === "Student" ? session.teacher_name : session.cohort_code,
                      session.session_type,
                    ].filter(Boolean);

                    return (
                      <div key={session.id} className={`tt-session tt-color-${color}`}>
                        <div className="tt-session-code">{session.course_code || "Course"}</div>
                        <div className="tt-session-title" title={session.course_title ?? ""}>
                          {session.course_title || "Untitled course"}
                        </div>
                        <div className="tt-session-meta">{formatTimeRange(session.start_time, session.end_time)}</div>
                        <div className="tt-session-meta">{metaParts.join(" · ")}</div>
                      </div>
                    );
                  })}
                </div>
              );
            })}
          </div>
        ))}
      </div>
    </div>
  );
}
