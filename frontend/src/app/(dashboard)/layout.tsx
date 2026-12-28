"use client";

import { useEffect } from "react";
import type { ReactNode } from "react";
import { usePathname, useRouter } from "next/navigation";

import { useAuth } from "@/context/AuthContext";
import { homeForRole } from "@/services/dashboard";
import Shell from "@/components/Shell";
import { Spinner } from "@/components/ui";
import type { Role } from "@/types/api";

const ROLE_BY_PREFIX: Record<string, Role> = {
  admin: "Admin",
  teacher: "Teacher",
  student: "Student",
};

/** Client-side RBAC guard. The backend enforces the same rules on every request. */
export default function DashboardLayout({ children }: { children: ReactNode }) {
  const { user, loading } = useAuth();
  const pathname = usePathname();
  const router = useRouter();

  const prefix = pathname.split("/")[1] ?? "";
  const requiredRole = ROLE_BY_PREFIX[prefix];
  const forbidden = Boolean(user && requiredRole && user.role !== requiredRole);

  useEffect(() => {
    if (loading) return;

    if (!user) {
      router.replace("/login");
      return;
    }

    if (forbidden) {
      router.replace(homeForRole(user.role));
    }
  }, [loading, user, forbidden, router]);

  if (loading || !user || forbidden) {
    return (
      <div className="full-page-loading">
        <Spinner label={loading ? "Checking your session…" : "Redirecting…"} />
      </div>
    );
  }

  return <Shell>{children}</Shell>;
}
