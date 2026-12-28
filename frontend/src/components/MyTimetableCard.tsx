"use client";

import { useCallback, useEffect, useState } from "react";

import { fetchMyTimetable, fetchMyTimetables } from "@/services/dashboard";
import { ApiError } from "@/utils/api";
import { Badge, EmptyState, ErrorBanner, Spinner, statusTone } from "@/components/ui";
import TimetableGrid from "@/components/TimetableGrid";
import type { MyTimetableResponse, Role, TimetableOption } from "@/types/api";

/** Timetable card with a version selector. Uses /me/timetables and /me/timetable (token required). */
export default function MyTimetableCard({ role }: { role: Role }) {
  const [timetables, setTimetables] = useState<TimetableOption[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [data, setData] = useState<MyTimetableResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(
    async (timetableId: number | null, signal?: AbortSignal) => {
      setLoading(true);
      setError(null);

      try {
        const result = await fetchMyTimetable(timetableId, signal);
        setData(result);
      } catch (caught) {
        if (caught instanceof DOMException && caught.name === "AbortError") return;
        setError(caught instanceof ApiError ? caught.message : "Could not load the timetable.");
      } finally {
        if (!signal?.aborted) setLoading(false);
      }
    },
    [],
  );

  useEffect(() => {
    const controller = new AbortController();

    fetchMyTimetables(controller.signal)
      .then((list) => {
        setTimetables(list);
        const firstId = list.length > 0 ? list[0].id : null;
        setSelectedId(firstId);
        return load(firstId, controller.signal);
      })
      .catch((caught) => {
        if (controller.signal.aborted) return;
        setError(caught instanceof ApiError ? caught.message : "Could not load timetables.");
        setLoading(false);
      });

    return () => controller.abort();
  }, [load]);

  const current = data?.timetable ?? null;
  const sessions = data?.sessions ?? [];
  const todayIndex = new Date().getDay() === 0 ? 0 : new Date().getDay() - 1;
  const classesToday = sessions.filter((session) => session.day_of_week === todayIndex).length;

  return (
    <div className="card">
      <div className="card-header">
        <div>
          <div className="card-title">Weekly timetable</div>
          <div className="card-subtitle">
            {current
              ? `${current.name} · ${current.term_name ?? "—"} · ${sessions.length} classes per week · ${classesToday} today`
              : "No timetable available yet"}
          </div>
        </div>
        <div className="toolbar">
          {current ? <Badge tone={statusTone(current.status)}>{current.status}</Badge> : null}
          {timetables.length > 1 ? (
            <select
              className="search-input"
              style={{ minWidth: 190 }}
              value={selectedId ?? ""}
              aria-label="Select timetable"
              onChange={(event) => {
                const nextId = Number(event.target.value);
                setSelectedId(nextId);
                void load(nextId);
              }}
            >
              {timetables.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.name} ({item.status})
                </option>
              ))}
            </select>
          ) : null}
        </div>
      </div>

      {error ? (
        <div className="card-body">
          <ErrorBanner message={error} />
        </div>
      ) : loading ? (
        <Spinner label="Loading timetable…" />
      ) : sessions.length === 0 ? (
        <EmptyState
          icon="🗓️"
          title="No scheduled classes"
          hint={
            role === "Admin"
              ? "Add sessions to a timetable to see them here."
              : "Your classes appear here after the timetable is published."
          }
        />
      ) : (
        <div className="card-body">
          <TimetableGrid sessions={sessions} role={role} />
        </div>
      )}
    </div>
  );
}
