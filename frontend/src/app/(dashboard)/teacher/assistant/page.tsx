"use client";

import { Badge, PageHeader } from "@/components/ui";
import AIAssistant from "@/components/AIAssistant";

export default function TeacherAssistantPage() {
  return (
    <>
      <PageHeader
        title="AI teaching assistant"
        subtitle="Lesson plans, assignment ideas and workload planning based on your courses, timetable and preferences."
      />

      <div className="card">
        <div className="card-header">
          <div>
            <div className="card-title">Ask the assistant</div>
            <div className="card-subtitle">The assistant uses your real classes and subjects as context</div>
          </div>
          <Badge tone="indigo">Ollama</Badge>
        </div>
        <AIAssistant role="Teacher" />
      </div>
    </>
  );
}
