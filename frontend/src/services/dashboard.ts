import { apiRequest } from "@/utils/api";
import { endpoints, timetableUrl } from "@/utils/endpoints";
import type {
  AIChatTurn,
  AIHealth,
  AIMode,
  AuthUser,
  MyCourse,
  MyTimetableResponse,
  SummaryResponse,
  TimetableOption,
} from "@/types/api";

// ------------------------------------------------------------------ my dashboard

export function fetchMyTimetables(signal?: AbortSignal): Promise<TimetableOption[]> {
  return apiRequest<TimetableOption[]>(endpoints.me.timetables, { signal });
}

export function fetchMyTimetable(timetableId?: number | null, signal?: AbortSignal): Promise<MyTimetableResponse> {
  return apiRequest<MyTimetableResponse>(timetableUrl(timetableId), { signal });
}

export function fetchMyCourses(signal?: AbortSignal): Promise<MyCourse[]> {
  return apiRequest<MyCourse[]>(endpoints.me.courses, { signal });
}

export function fetchMySummary(signal?: AbortSignal): Promise<SummaryResponse> {
  return apiRequest<SummaryResponse>(endpoints.me.summary, { signal });
}

// ------------------------------------------------------------------ AI assistant

export function fetchAIHealth(signal?: AbortSignal): Promise<AIHealth> {
  return apiRequest<AIHealth>(endpoints.ai.health, { signal });
}

export function chatWithAI(payload: {
  message: string;
  mode: AIMode;
  history: AIChatTurn[];
}): Promise<{ reply: string; model: string; mode: string }> {
  return apiRequest(endpoints.ai.chat, { method: "POST", body: payload });
}

// ------------------------------------------------------------------ role helpers

export function homeForRole(role: AuthUser["role"]): string {
  if (role === "Admin") return "/admin";
  if (role === "Teacher") return "/teacher";
  return "/student";
}
