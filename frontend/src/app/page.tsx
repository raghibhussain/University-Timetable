"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

import { useAuth } from "@/context/AuthContext";
import { homeForRole } from "@/services/dashboard";
import { Spinner } from "@/components/ui";

export default function HomePage() {
  const { user, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (loading) return;
    router.replace(user ? homeForRole(user.role) : "/login");
  }, [loading, user, router]);

  return (
    <div className="full-page-loading">
      <Spinner label="Opening SUTS…" />
    </div>
  );
}
