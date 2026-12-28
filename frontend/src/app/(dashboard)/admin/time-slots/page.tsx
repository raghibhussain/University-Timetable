"use client";

import ResourceManager from "@/components/ResourceManager";
import { adminResources } from "@/config/adminResources";

export default function AdminTimeSlotsPage() {
  return <ResourceManager config={adminResources.timeSlots} />;
}
