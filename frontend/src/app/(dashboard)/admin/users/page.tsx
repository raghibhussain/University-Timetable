"use client";

import ResourceManager from "@/components/ResourceManager";
import { adminResources } from "@/config/adminResources";

export default function AdminUsersPage() {
  return <ResourceManager config={adminResources.users} />;
}
