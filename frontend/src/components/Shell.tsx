"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";

import { useAuth } from "@/context/AuthContext";
import { initials } from "@/utils/format";
import type { Role } from "@/types/api";

interface NavItem {
  href: string;
  label: string;
  icon: string;
}

const NAV_BY_ROLE: Record<Role, { section: string; items: NavItem[] }[]> = {
  Admin: [
    {
      section: "Overview",
      items: [
        { href: "/admin", label: "Dashboard", icon: "◧" },
        { href: "/admin/assistant", label: "AI assistant", icon: "✨" },
      ],
    },
    {
      section: "People",
      items: [
        { href: "/admin/users", label: "User accounts", icon: "◉" },
        { href: "/admin/teachers", label: "Teachers", icon: "✎" },
        { href: "/admin/students", label: "Students", icon: "🎓" },
      ],
    },
    {
      section: "Academics",
      items: [
        { href: "/admin/courses", label: "Courses", icon: "▤" },
        { href: "/admin/terms", label: "Academic terms", icon: "◷" },
        { href: "/admin/time-slots", label: "Time slots", icon: "⏱" },
        { href: "/admin/rooms", label: "Rooms", icon: "⌂" },
      ],
    },
    {
      section: "Scheduling",
      items: [
        { href: "/admin/timetables", label: "Timetables", icon: "▦" },
        { href: "/admin/sessions", label: "Sessions", icon: "◫" },
        { href: "/admin/preferences", label: "Teacher preferences", icon: "☰" },
      ],
    },
  ],
  Teacher: [
    {
      section: "Teaching",
      items: [
        { href: "/teacher", label: "Dashboard", icon: "◧" },
        { href: "/teacher/preferences", label: "My preferences", icon: "☰" },
        { href: "/teacher/assistant", label: "AI assistant", icon: "✨" },
      ],
    },
  ],
  Student: [
    {
      section: "Study",
      items: [
        { href: "/student", label: "Dashboard", icon: "◧" },
        { href: "/student/assistant", label: "AI study planner", icon: "✨" },
      ],
    },
  ],
};

const ROLE_LABEL: Record<Role, string> = {
  Admin: "Administrator",
  Teacher: "Teacher",
  Student: "Student",
};

export default function Shell({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const { user, logout } = useAuth();

  if (!user) return null;

  const groups = NAV_BY_ROLE[user.role];

  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">SUTS</div>
          <div style={{ minWidth: 0 }}>
            <div className="brand-name">Smart University Timetable System</div>
            <div className="brand-sub">{ROLE_LABEL[user.role]} workspace</div>
          </div>
        </div>

        <nav aria-label="Main navigation">
          {groups.map((group) => (
            <div key={group.section}>
              <div className="nav-section">{group.section}</div>
              {group.items.map((item) => {
                const active = pathname === item.href;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    className={`nav-link${active ? " active" : ""}`}
                    aria-current={active ? "page" : undefined}
                  >
                    <span className="nav-icon" aria-hidden>
                      {item.icon}
                    </span>
                    {item.label}
                  </Link>
                );
              })}
            </div>
          ))}
        </nav>

        <div className="sidebar-footer">
          <div className="sidebar-user">
            <div className="avatar">{initials(user.full_name ?? user.email)}</div>
            <div style={{ minWidth: 0 }}>
              <div className="sidebar-user-name">{user.full_name ?? user.email}</div>
              <div className="sidebar-user-email">{user.email}</div>
            </div>
          </div>
          <button type="button" className="btn btn-ghost btn-sm" onClick={logout}>
            Sign out
          </button>
        </div>
      </aside>

      <main className="main">{children}</main>
    </div>
  );
}
