"use client";

import ResourceManager from "@/components/ResourceManager";
import { adminResources } from "@/config/adminResources";

export default function AdminCoursesPage() {
  return <ResourceManager config={adminResources.courses} />;
}
