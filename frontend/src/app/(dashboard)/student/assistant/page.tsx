"use client";

import { Badge, PageHeader } from "@/components/ui";
import AIAssistant from "@/components/AIAssistant";

export default function StudentAssistantPage() {
  return (
    <>
      <PageHeader
        title="AI study planner"
        subtitle="Study plans for your subjects, tasks and assignments, planned around your real class timetable."
      />

      <div className="card">
        <div className="card-header">
          <div>
            <div className="card-title">Ask the study assistant</div>
            <div className="card-subtitle">The assistant uses your enrolled courses and timetable as context</div>
          </div>
          <Badge tone="indigo">Ollama</Badge>
        </div>
        <AIAssistant role="Student" />
      </div>
    </>
  );
}
