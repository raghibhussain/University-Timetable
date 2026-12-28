"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { useAuth } from "@/context/AuthContext";
import { fetchMySummary } from "@/services/dashboard";
import { ApiError, listResource } from "@/utils/api";
import { Badge, ErrorBanner, PageHeader, StatCard } from "@/components/ui";
import AIAssistant from "@/components/AIAssistant";
import MyCoursesCard from "@/components/MyCoursesCard";
import MyTimetableCard from "@/components/MyTimetableCard";
import type { ResourceRow } from "@/types/api";

export default function TeacherDashboardPage() {
  const { user } = useAuth();
  const [stats, setStats] = useState<Record<string, number>>({});
  const [preference, setPreference] = useState<ResourceRow | null>(null);
  const [preferenceChecked, setPreferenceChecked] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();

    Promise.all([
      fetchMySummary(controller.signal),
      user?.teacher_id
        ? listResource<ResourceRow>("teacher-preferences", { limit: 10, teacher_id: user.teacher_id })
        : Promise.resolve([] as ResourceRow[]),
    ])
      .then(([summary, preferences]) => {
        setStats(summary.stats);
        setPreference(preferences[0] ?? null);
      })
      .catch((caught) => {
        if (controller.signal.aborted) return;
        setError(caught instanceof ApiError ? caught.message : "Could not load your dashboard.");
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setPreferenceChecked(true);
          setLoading(false);
        }
      });

    return () => controller.abort();
  }, [user?.teacher_id]);

  return (
    <>
      <PageHeader
        title={`Hello, ${user?.full_name ?? user?.email ?? "Teacher"}`}
        subtitle={
          user?.teacher
            ? `${user.teacher.designation ?? "Teacher"} · ${user.teacher.employee_id}`
            : "Your teaching dashboard"
        }
        actions={
          <Link href="/teacher/assistant" className="btn btn-secondary">
            ✨ Open AI assistant
          </Link>
        }
      />

      <ErrorBanner message={error} />

      {loading ? (
        <div className="stats-grid">
          {[0, 1, 2, 3].map((item) => (
            <div key={item} className="stat-card" style={{ minHeight: 92 }} />
          ))}
        </div>
      ) : (
        <div className="stats-grid">
          <StatCard label="My courses" value={stats.courses ?? 0} hint="Active assignments" />
          <StatCard label="Weekly classes" value={stats.weekly_sessions ?? 0} hint="Published timetable" />
          <StatCard
            label="Preferences"
            value={
              !user?.teacher_id ? "Not linked" : preferenceChecked ? (preference ? "Set" : "Not set") : "…"
            }
            hint={user?.teacher_id ? "Used by the scheduler" : "No teacher profile linked"}
          />
          <StatCard label="Pending leaves" value={stats.pending_leaves ?? 0} hint="Awaiting approval" />
        </div>
      )}

      <div className="grid-2">
        <MyTimetableCard role="Teacher" />

        <div className="stack">
          <div className="card">
            <div className="card-header">
              <div>
                <div className="card-title">My teaching preferences</div>
                <div className="card-subtitle">Preferred period, daily load and class pattern</div>
              </div>
              {user?.teacher_id ? (
                <Link href="/teacher/preferences" className="btn btn-secondary btn-sm">
                  {preference ? "Edit" : "Set preferences"}
                </Link>
              ) : null}
            </div>
            <div className="card-body">
              {!user?.teacher_id ? (
                <p style={{ color: "var(--muted)" }}>
                  Your account is not linked to a teacher profile yet. Ask an administrator to link it to your
                  teacher record. Preferences are available after that.
                </p>
              ) : preference ? (
                <dl className="kv">
                  <dt>Preferred period</dt>
                  <dd>
                    <Badge tone="indigo">{String(preference.preferred_period)}</Badge>
                  </dd>
                  <dt>Max daily hours</dt>
                  <dd>{preference.max_daily_hours ? `${String(preference.max_daily_hours)} hours` : "No limit"}</dd>
                  <dt>Consecutive classes</dt>
                  <dd>
                    {preference.avoid_consecutive_classes
                      ? "Avoid"
                      : preference.prefer_consecutive_classes
                        ? "Prefer"
                        : "No preference"}
                  </dd>
                  <dt>Notes</dt>
                  <dd>{preference.notes ? String(preference.notes) : "—"}</dd>
                </dl>
              ) : (
                <p style={{ color: "var(--muted)" }}>
                  You have not set preferences yet. Add them so the scheduler can place your classes in the best
                  time slots.
                </p>
              )}
            </div>
          </div>

          <MyCoursesCard role="Teacher" />
        </div>
      </div>

      <div style={{ marginTop: 18 }}>
        <div className="card">
          <div className="card-header">
            <div>
              <div className="card-title">AI teaching assistant</div>
              <div className="card-subtitle">Class preparation, lessons, assignments and weekly workload planning</div>
            </div>
            <Badge tone="indigo">Ollama</Badge>
          </div>
          <AIAssistant role="Teacher" compact />
        </div>
      </div>
    </>
  );
}
