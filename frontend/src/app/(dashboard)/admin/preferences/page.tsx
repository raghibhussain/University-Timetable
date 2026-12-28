"use client";

import ResourceManager from "@/components/ResourceManager";
import { adminResources } from "@/config/adminResources";

export default function AdminPreferencesPage() {
  return <ResourceManager config={adminResources.preferences} />;
}
