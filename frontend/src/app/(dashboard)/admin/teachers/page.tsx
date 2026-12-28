"use client";

import ResourceManager from "@/components/ResourceManager";
import { adminResources } from "@/config/adminResources";

export default function AdminTeachersPage() {
  return <ResourceManager config={adminResources.teachers} />;
}
