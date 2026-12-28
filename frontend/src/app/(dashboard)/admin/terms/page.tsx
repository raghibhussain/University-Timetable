"use client";

import ResourceManager from "@/components/ResourceManager";
import { adminResources } from "@/config/adminResources";

export default function AdminTermsPage() {
  return <ResourceManager config={adminResources.terms} />;
}
