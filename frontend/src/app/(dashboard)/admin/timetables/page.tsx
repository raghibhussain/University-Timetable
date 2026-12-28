"use client";

import ResourceManager from "@/components/ResourceManager";
import { adminResources } from "@/config/adminResources";

export default function AdminTimetablesPage() {
  return <ResourceManager config={adminResources.timetables} />;
}
