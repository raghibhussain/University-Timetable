"use client";

import { Badge, PageHeader } from "@/components/ui";
import AIAssistant from "@/components/AIAssistant";

export default function AdminAssistantPage() {
  return (
    <>
      <PageHeader
        title="AI admin assistant"
        subtitle="Ask about timetables, programmes, courses, rooms and scheduling steps. The assistant uses your live database counts as context."
      />

      <div className="card">
        <div className="card-header">
          <div>
            <div className="card-title">Ask the assistant</div>
            <div className="card-subtitle">The assistant uses real counts, programmes and timetables as context</div>
          </div>
          <Badge tone="indigo">Ollama</Badge>
        </div>
        <AIAssistant role="Admin" />
      </div>
    </>
  );
}
