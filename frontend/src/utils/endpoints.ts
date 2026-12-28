/**
 * Single place for every backend endpoint and the base URL.
 * Every call goes through src/utils/api.ts and carries the Bearer token.
 */

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/+$/, "") ?? "http://127.0.0.1:8000/api/v1";

export const STORAGE_KEYS = {
  token: "ut_access_token",
  user: "ut_user",
} as const;

export const endpoints = {
  auth: {
    login: `${API_BASE_URL}/auth/login`,
    passwordSetupInfo: `${API_BASE_URL}/auth/password-setup`,
    setPassword: `${API_BASE_URL}/auth/set-password`,
    me: `${API_BASE_URL}/auth/me`,
  },
  me: {
    timetables: `${API_BASE_URL}/me/timetables`,
    timetable: `${API_BASE_URL}/me/timetable`,
    courses: `${API_BASE_URL}/me/courses`,
    summary: `${API_BASE_URL}/me/summary`,
  },
  ai: {
    chat: `${API_BASE_URL}/ai/chat`,
    health: `${API_BASE_URL}/ai/health`,
  },
  resources: {
    "user-accounts": `${API_BASE_URL}/user-accounts`,
    teachers: `${API_BASE_URL}/teachers`,
    students: `${API_BASE_URL}/students`,
    courses: `${API_BASE_URL}/courses`,
    rooms: `${API_BASE_URL}/rooms`,
    "time-slots": `${API_BASE_URL}/time-slots`,
    "academic-terms": `${API_BASE_URL}/academic-terms`,
    timetables: `${API_BASE_URL}/timetables`,
    "scheduled-sessions": `${API_BASE_URL}/scheduled-sessions`,
    "teacher-preferences": `${API_BASE_URL}/teacher-preferences`,
    "teaching-assignments": `${API_BASE_URL}/teaching-assignments`,
    "course-offerings": `${API_BASE_URL}/course-offerings`,
  },
} as const;

export type ResourceKey = keyof typeof endpoints.resources;

export function resourceUrl(key: ResourceKey, id?: number | string): string {
  const base = endpoints.resources[key];
  return id === undefined ? `${base}/` : `${base}/${id}`;
}

export function timetableUrl(timetableId?: number | null): string {
  if (timetableId) {
    return `${endpoints.me.timetable}?timetable_id=${encodeURIComponent(timetableId)}`;
  }
  return endpoints.me.timetable;
}
