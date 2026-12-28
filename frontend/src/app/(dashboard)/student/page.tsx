"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { useAuth } from "@/context/AuthContext";
import { fetchMySummary } from "@/services/dashboard";
import { ApiError } from "@/utils/api";
import { Badge, ErrorBanner, PageHeader, StatCard } from "@/components/ui";
import AIAssistant from "@/components/AIAssistant";
import MyCoursesCard from "@/components/MyCoursesCard";
import MyTimetableCard from "@/components/MyTimetableCard";

export default function StudentDashboardPage() {
  const { user } = useAuth();
  const [stats, setStats] = useState<Record<string, number>>({});
  const [loaded, setLoaded] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();

    fetchMySummary(controller.signal)
      .then((summary) => setStats(summary.stats))
      .catch((caught) => {
        if (controller.signal.aborted) return;
        setError(caught instanceof ApiError ? caught.message : "Could not load your dashboard.");
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoaded(true);
      });

    return () => controller.abort();
  }, []);

  return (
    <>
      <PageHeader
        title={`Hi, ${user?.full_name ?? user?.email ?? "Student"}`}
        subtitle={
          user?.student
            ? `${user.student.student_number} · Cohort #${user.student.cohort_id}`
            : "Your study dashboard"
        }
        actions={
          <Link href="/student/assistant" className="btn btn-secondary">
            ✨ Open AI study planner
          </Link>
        }
      />

      <ErrorBanner message={error} />

      <div className="stats-grid">
        <StatCard label="Enrolled courses" value={loaded ? stats.enrolled_courses ?? 0 : "…"} hint="Current enrolments" />
        <StatCard label="Weekly classes" value={loaded ? stats.weekly_sessions ?? 0 : "…"} hint="Published timetable" />
        <StatCard label="Registered terms" value={loaded ? stats.registered_terms ?? 0 : "…"} hint="Active registrations" />
      </div>

      <div className="grid-2">
        <MyTimetableCard role="Student" />

        <div className="stack">
          <MyCoursesCard role="Student" />

          <div className="card">
            <div className="card-header">
              <div>
                <div className="card-title">Study planner</div>
                <div className="card-subtitle">Turn your classes into a weekly study routine</div>
              </div>
              <Badge tone="indigo">AI</Badge>
            </div>
            <div className="card-body">
              <p style={{ color: "var(--muted)", fontSize: 13.5 }}>
                Ask for a weekly study plan, a task checklist for assignments, or help with a subject. The assistant
                sees only your enrolled courses and your timetable, and it keeps study blocks out of class time.
              </p>
              <Link href="/student/assistant" className="btn btn-primary" style={{ marginTop: 14 }}>
                ✨ Plan my study week
              </Link>
            </div>
          </div>
        </div>
      </div>

      <div style={{ marginTop: 18 }}>
        <div className="card">
          <div className="card-header">
            <div>
              <div className="card-title">AI study assistant</div>
              <div className="card-subtitle">Subjects · Tasks · Assignments · Course classes</div>
            </div>
            <Badge tone="indigo">Ollama</Badge>
          </div>
          <AIAssistant role="Student" compact />
        </div>
      </div>
    </>
  );
}
