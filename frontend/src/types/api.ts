export type Role = "Admin" | "Teacher" | "Student";

export interface TeacherProfile {
  id: number;
  employee_id: string;
  full_name: string;
  email: string;
  designation: string | null;
  specialization: string | null;
  department_id: number | null;
}

export interface StudentProfile {
  id: number;
  student_number: string;
  full_name: string;
  email: string | null;
  cohort_id: number;
}

export interface AuthUser {
  id: number;
  email: string;
  role: Role;
  is_active: boolean;
  last_login: string | null;
  teacher_id: number | null;
  student_id: number | null;
  full_name: string | null;
  teacher: TeacherProfile | null;
  student: StudentProfile | null;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
  user: AuthUser;
}

export interface PasswordSetupInfo {
  email: string;
  role: Role;
}

export interface PasswordSetupResult {
  detail: string;
}

export interface TimetableOption {
  id: number;
  name: string;
  version_number: number;
  status: string;
  academic_term_id: number;
  term_name: string | null;
  term_code: string | null;
}

export interface MySession {
  id: number;
  timetable_id: number;
  timetable_name: string;
  day_of_week: number;
  start_time: string;
  end_time: string;
  session_type: string;
  course_offering_id: number;
  course_code: string | null;
  course_title: string | null;
  teacher_name: string | null;
  room_name: string | null;
  room_building: string | null;
  cohort_code: string | null;
}

export interface MyTimetableResponse {
  timetable: TimetableOption | null;
  sessions: MySession[];
}

export interface MyCourse {
  offering_id: number;
  course_code: string | null;
  course_title: string | null;
  credit_hours: number | null;
  course_type: string | null;
  cohort_code: string | null;
  term_name: string | null;
  term_code: string | null;
  status: string | null;
  teachers: string[];
  session_count: number;
}

export interface SummaryResponse {
  role: Role;
  stats: Record<string, number>;
}

export interface AIHealth {
  available: boolean;
  model: string;
  model_ready: boolean;
  message: string;
}

export type AIMode = "general" | "study_plan" | "task_plan" | "class_prep" | "admin_plan";

export interface AIChatTurn {
  role: "user" | "assistant";
  content: string;
}

export type ResourceRow = Record<string, unknown>;
