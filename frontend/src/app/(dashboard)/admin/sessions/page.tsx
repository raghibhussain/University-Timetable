"use client";

import ResourceManager from "@/components/ResourceManager";
import { adminResources } from "@/config/adminResources";

export default function AdminSessionsPage() {
  return <ResourceManager config={adminResources.sessions} />;
}
