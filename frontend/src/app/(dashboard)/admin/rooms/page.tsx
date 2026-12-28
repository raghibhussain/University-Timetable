"use client";

import ResourceManager from "@/components/ResourceManager";
import { adminResources } from "@/config/adminResources";

export default function AdminRoomsPage() {
  return <ResourceManager config={adminResources.rooms} />;
}
