"use client";

import ResourceManager from "@/components/ResourceManager";
import { adminResources } from "@/config/adminResources";

export default function AdminStudentsPage() {
  return <ResourceManager config={adminResources.students} />;
}
