"use client";

import { useCallback, useEffect, useRef, useState } from "react";

import { chatWithAI, fetchAIHealth } from "@/services/dashboard";
import { ApiError } from "@/utils/api";
import { STORAGE_KEYS } from "@/utils/endpoints";
import { EmptyState, Spinner } from "@/components/ui";
import type { AIChatTurn, AIHealth, AIMode, Role } from "@/types/api";

interface AIAssistantProps {
  role: Role;
  compact?: boolean;
}

interface ModeConfig {
  id: AIMode;
  label: string;
  suggestions: string[];
}

const STUDENT_MODES: ModeConfig[] = [
  {
    id: "study_plan",
    label: "Weekly study plan",
    suggestions: [
      "Make my weekly study plan",
      "Plan free slots for revision before next week",
      "Suggest a study routine for my subjects",
    ],
  },
  {
    id: "task_plan",
    label: "Tasks & assignments",
    suggestions: [
      "Break my assignments into a task checklist",
      "Plan my upcoming tasks for this week",
      "Help me schedule my project work",
    ],
  },
  {
    id: "general",
    label: "Ask a question",
    suggestions: [
      "Explain how to prepare for my next class",
      "Give me tips to manage study time",
    ],
  },
];

const TEACHER_MODES: ModeConfig[] = [
  {
    id: "class_prep",
    label: "Class preparation",
    suggestions: [
      "Prepare a lesson plan for my next class",
      "Give me an assignment idea for my course",
      "Suggest class activities for a 60 minute lecture",
    ],
  },
  {
    id: "task_plan",
    label: "Workload planner",
    suggestions: [
      "Plan my teaching week around my classes",
      "Organise grading and preparation tasks for this week",
      "Suggest a plan to balance my courses",
    ],
  },
  {
    id: "general",
    label: "Ask a question",
    suggestions: ["Give me a quiz idea for my subject", "How can I support weak students?"],
  },
];

const ADMIN_MODES: ModeConfig[] = [
  {
    id: "general",
    label: "Ask a question",
    suggestions: [
      "Suggest timetable scheduling best practices",
      "How do I publish a timetable safely?",
      "Which programmes and courses are in the database?",
    ],
  },
  {
    id: "admin_plan",
    label: "Task checklist",
    suggestions: [
      "Make a checklist to prepare a new semester timetable",
      "List the steps to add a new programme and its courses",
      "How do I check room and time slot conflicts?",
    ],
  },
];

function modesForRole(role: Role): ModeConfig[] {
  if (role === "Student") return STUDENT_MODES;
  if (role === "Teacher") return TEACHER_MODES;
  return ADMIN_MODES;
}

const MAX_HISTORY = 10;
const MAX_STORED_MESSAGES = 100;

function chatStorageKey(role: Role): string {
  let userId = "guest";

  try {
    const raw = window.localStorage.getItem(STORAGE_KEYS.user);
    if (raw) {
      const parsed = JSON.parse(raw) as { id?: number | string };
      if (parsed?.id !== undefined) userId = String(parsed.id);
    }
  } catch {
    // Use the guest key when saved user data is missing or blocked.
  }

  return `ut_ai_chat_${role}_${userId}`;
}

function loadStoredMessages(role: Role): AIChatTurn[] {
  if (typeof window === "undefined") return [];

  try {
    const raw = window.localStorage.getItem(chatStorageKey(role));
    if (!raw) return [];
    const parsed: unknown = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];

    return parsed
      .filter(
        (item): item is AIChatTurn =>
          !!item &&
          typeof item === "object" &&
          (item as AIChatTurn).role !== undefined &&
          ((item as AIChatTurn).role === "user" || (item as AIChatTurn).role === "assistant") &&
          typeof (item as AIChatTurn).content === "string",
      )
      .slice(-MAX_STORED_MESSAGES);
  } catch {
    return [];
  }
}

function saveStoredMessages(role: Role, messages: AIChatTurn[]) {
  if (typeof window === "undefined") return;

  try {
    if (messages.length === 0) {
      window.localStorage.removeItem(chatStorageKey(role));
    } else {
      window.localStorage.setItem(
        chatStorageKey(role),
        JSON.stringify(messages.slice(-MAX_STORED_MESSAGES)),
      );
    }
  } catch {
    // Storage can be blocked by browser privacy settings. The chat still works in memory.
  }
}

function modeStorageKey(role: Role): string {
  return `ut_ai_mode_${role}`;
}

function loadStoredMode(role: Role): AIMode | null {
  if (typeof window === "undefined") return null;

  try {
    const value = window.localStorage.getItem(modeStorageKey(role));
    const modes = modesForRole(role);
    return modes.some((item) => item.id === value) ? (value as AIMode) : null;
  } catch {
    return null;
  }
}

export default function AIAssistant({ role, compact = false }: AIAssistantProps) {
  const modes = modesForRole(role);
  const [mode, setMode] = useState<AIMode>(() => loadStoredMode(role) ?? modes[0].id);
  const [messages, setMessages] = useState<AIChatTurn[]>(() => loadStoredMessages(role));
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [health, setHealth] = useState<AIHealth | null>(null);
  const [healthLoading, setHealthLoading] = useState(true);
  const listRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const controller = new AbortController();

    fetchAIHealth(controller.signal)
      .then((result) => setHealth(result))
      .catch(() => {
        if (!controller.signal.aborted) {
          setHealth({
            available: false,
            model: "unknown",
            model_ready: false,
            message: "Could not check the AI service.",
          });
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) setHealthLoading(false);
      });

    return () => controller.abort();
  }, []);

  useEffect(() => {
    saveStoredMessages(role, messages);
  }, [role, messages]);

  useEffect(() => {
    if (typeof window === "undefined") return;
    try {
      window.localStorage.setItem(modeStorageKey(role), mode);
    } catch {
      // Ignore blocked storage.
    }
  }, [role, mode]);

  useEffect(() => {
    listRef.current?.scrollTo({ top: listRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, sending]);

  const send = useCallback(
    async (text: string) => {
      const trimmed = text.trim();
      if (!trimmed || sending) return;

      const history = messages.slice(-MAX_HISTORY);
      const nextMessages: AIChatTurn[] = [...messages, { role: "user", content: trimmed }];

      setMessages(nextMessages);
      setInput("");
      setError(null);
      setSending(true);

      try {
        const response = await chatWithAI({ message: trimmed, mode, history });
        setMessages((current) => [...current, { role: "assistant", content: response.reply }]);
      } catch (caught) {
        const message = caught instanceof ApiError ? caught.message : "The AI assistant failed. Try again.";
        setError(message);
        setMessages((current) => current.slice(0, -1));
        setInput(trimmed);
      } finally {
        setSending(false);
      }
    },
    [messages, mode, sending],
  );

  const activeMode = modes.find((item) => item.id === mode) ?? modes[0];

  const notReady = health !== null && (!health.available || !health.model_ready);

  return (
    <div className="ai-panel">
      <div className="ai-modes">
        {modes.map((item) => (
          <button
            key={item.id}
            type="button"
            className={`ai-mode-btn${mode === item.id ? " active" : ""}`}
            onClick={() => setMode(item.id)}
          >
            {item.label}
          </button>
        ))}
      </div>

      {healthLoading ? (
        <div style={{ padding: "10px 20px 0" }}>
          <span className="ai-typing">Checking AI service…</span>
        </div>
      ) : null}

      {notReady && health ? (
        <div className="ai-notice">
          {health.message} {health.model_ready ? "" : `(model: ${health.model})`}
        </div>
      ) : null}

      {!notReady && health ? (
        <div style={{ padding: "8px 20px 0", fontSize: 12, color: "var(--muted)" }}>
          Powered by Ollama · model <strong>{health.model}</strong>
        </div>
      ) : null}

      <div className="ai-messages" ref={listRef} style={compact ? { maxHeight: 320 } : undefined}>
        {messages.length === 0 ? (
          <EmptyState
            icon="✨"
            title={
              role === "Teacher"
                ? "Plan classes and assignments"
                : role === "Admin"
                  ? "Ask about timetables and university data"
                  : "Plan your study schedule"
            }
            hint="Pick a mode, then choose a suggestion or type your own question."
          />
        ) : (
          messages.map((message, index) => (
            <div
              key={`${message.role}-${index}`}
              className={`ai-msg ${message.role === "user" ? "ai-msg-user" : "ai-msg-assistant"}`}
            >
              <div className="ai-msg-role">{message.role === "user" ? "You" : "Assistant"}</div>
              {message.content}
            </div>
          ))
        )}
        {sending ? (
          <div className="ai-msg ai-msg-assistant">
            <div className="ai-msg-role">Assistant</div>
            <span className="ai-typing">Thinking… this can take a few seconds.</span>
          </div>
        ) : null}
      </div>

      {error ? (
        <div style={{ padding: "0 20px 10px" }}>
          <div className="form-error">{error}</div>
        </div>
      ) : null}

      <div className="ai-suggestions">
        {activeMode.suggestions.map((suggestion) => (
          <button
            key={suggestion}
            type="button"
            className="ai-chip"
            disabled={sending}
            onClick={() => send(suggestion)}
          >
            {suggestion}
          </button>
        ))}
      </div>

      <form
        className="ai-composer"
        onSubmit={(event) => {
          event.preventDefault();
          void send(input);
        }}
      >
        <textarea
          value={input}
          onChange={(event) => setInput(event.target.value)}
          placeholder={
            role === "Teacher"
              ? "Ask for a lesson plan, assignment idea or weekly plan…"
              : role === "Admin"
                ? "Ask about timetables, programmes, courses or scheduling steps…"
                : "Ask for a study plan, task list or subject help…"
          }
          maxLength={2000}
          disabled={sending}
          onKeyDown={(event) => {
            if (event.key === "Enter" && !event.shiftKey) {
              event.preventDefault();
              void send(input);
            }
          }}
        />
        <button type="submit" className="btn btn-primary" disabled={sending || !input.trim()}>
          {sending ? <span className="spinner" style={{ width: 14, height: 14 }} /> : "Send"}
        </button>
      </form>
    </div>
  );
}
