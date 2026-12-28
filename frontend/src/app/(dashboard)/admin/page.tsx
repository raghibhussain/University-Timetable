"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { useAuth } from "@/context/AuthContext";
import { fetchMySummary } from "@/services/dashboard";
import { ApiError } from "@/utils/api";
import { ErrorBanner, PageHeader, StatCard, Spinner } from "@/components/ui";
import MyTimetableCard from "@/components/MyTimetableCard";
import AIAssistant from "@/components/AIAssistant";

const STAT_LABELS: { key: string; label: string; hint?: string }[] = [
  { key: "user_accounts", label: "User accounts", hint: "All roles" },
  { key: "teachers", label: "Teachers" },
  { key: "students", label: "Students" },
  { key: "courses", label: "Courses" },
  { key: "rooms", label: "Rooms" },
  { key: "time_slots", label: "Time slots" },
  { key: "timetables", label: "Timetables", hint: "All versions" },
  { key: "published_timetables", label: "Published", hint: "Visible to users" },
  { key: "sessions", label: "Sessions", hint: "Scheduled classes" },
  { key: "preferences", label: "Preferences", hint: "Teacher preferences" },
  { key: "pending_leaves", label: "Pending leaves", hint: "Teacher leave requests" },
  { key: "programmes", label: "Programmes" },
];

const QUICK_LINKS = [
  { href: "/admin/users", label: "Manage user accounts", icon: "◉" },
  { href: "/admin/timetables", label: "Create or publish a timetable", icon: "▦" },
  { href: "/admin/sessions", label: "Schedule class sessions", icon: "◫" },
  { href: "/admin/preferences", label: "Review teacher preferences", icon: "☰" },
  { href: "/admin/assistant", label: "Ask the AI assistant", icon: "✨" },
];

export default function AdminDashboardPage() {
  const { user } = useAuth();
  const [stats, setStats] = useState<Record<string, number>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();

    fetchMySummary(controller.signal)
      .then((result) => setStats(result.stats))
      .catch((caught) => {
        if (controller.signal.aborted) return;
        setError(caught instanceof ApiError ? caught.message : "Could not load summary.");
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });

    return () => controller.abort();
  }, []);

  return (
    <>
      <PageHeader
        title={`Welcome back, ${user?.full_name ?? user?.email ?? "Admin"}`}
        subtitle="Full control of accounts, academics and the timetable. Every change is saved through the secure API."
      />

      <ErrorBanner message={error} />

      {loading ? (
        <Spinner label="Loading overview…" />
      ) : (
        <div className="stats-grid">
          {STAT_LABELS.map((item) => (
            <StatCard key={item.key} label={item.label} value={stats[item.key] ?? 0} hint={item.hint} />
          ))}
        </div>
      )}

      <div className="grid-2">
        <MyTimetableCard role="Admin" />

        <div className="stack">
          <div className="card">
            <div className="card-header">
              <div>
                <div className="card-title">Quick actions</div>
                <div className="card-subtitle">Common admin tasks</div>
              </div>
            </div>
            <div className="card-body">
              <div className="stack" style={{ gap: 8 }}>
                {QUICK_LINKS.map((link) => (
                  <Link key={link.href} href={link.href} className="nav-link" style={{ color: "var(--text)", border: "1px solid var(--border)" }}>
                    <span className="nav-icon" aria-hidden>
                      {link.icon}
                    </span>
                    {link.label}
                  </Link>
                ))}
              </div>
            </div>
          </div>

          <div className="card">
            <div className="card-header">
              <div>
                <div className="card-title">Role access</div>
                <div className="card-subtitle">What each role can do</div>
              </div>
            </div>
            <div className="card-body">
              <dl className="kv">
                <dt>Admin</dt>
                <dd>Full access to every resource, AI operations assistant</dd>
                <dt>Teacher</dt>
                <dd>Own timetable, own preferences, AI class prep</dd>
                <dt>Student</dt>
                <dd>Own timetable, own courses, AI study planner</dd>
              </dl>
            </div>
          </div>
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <div>
            <div className="card-title">AI admin assistant</div>
            <div className="card-subtitle">Ask about timetables, programmes, courses or scheduling steps</div>
          </div>
          <Link href="/admin/assistant" className="btn btn-secondary">
            ✨ Open AI assistant
          </Link>
        </div>
        <AIAssistant role="Admin" compact />
      </div>
    </>
  );
}
