import type { ResourceKey } from "@/utils/endpoints";
import type { ResourceRow } from "@/types/api";

export type FieldType = "text" | "email" | "password" | "number" | "textarea" | "select" | "checkbox" | "date" | "time";

export type ColumnFormat =
  | "text"
  | "strong"
  | "muted"
  | "bool"
  | "datetime"
  | "role"
  | "status"
  | "day"
  | "time"
  | "badge"
  | "tags";

export interface SelectOption {
  label: string;
  value: string | number;
}

export interface FieldDef {
  name: string;
  label: string;
  type?: FieldType;
  requiredOnCreate?: boolean;
  requiredOnEdit?: boolean;
  createOnly?: boolean;
  editOnly?: boolean;
  full?: boolean;
  options?: SelectOption[];
  optionsResource?: ResourceKey;
  optionLabel?: (row: ResourceRow) => string;
  placeholder?: string;
  help?: string;
  defaultValue?: unknown;
}

export interface ColumnDef {
  key: string;
  label: string;
  format?: ColumnFormat;
}

export interface ResourceConfig {
  resource: ResourceKey;
  title: string;
  description: string;
  singular: string;
  columns: ColumnDef[];
  fields: FieldDef[];
  searchKeys: string[];
  readOnly?: boolean;
  allowCreate?: boolean;
  allowEdit?: boolean;
  allowDelete?: boolean;
}

const DAY_OPTIONS = [
  { label: "Monday", value: 0 },
  { label: "Tuesday", value: 1 },
  { label: "Wednesday", value: 2 },
  { label: "Thursday", value: 3 },
  { label: "Friday", value: 4 },
  { label: "Saturday", value: 5 },
];

const PERIOD_OPTIONS = [
  { label: "Morning", value: "Morning" },
  { label: "Afternoon", value: "Afternoon" },
  { label: "Evening", value: "Evening" },
  { label: "Any", value: "Any" },
];

const ROOM_TYPE_OPTIONS = [
  { label: "Classroom", value: "Classroom" },
  { label: "Lecture Room", value: "Lecture Room" },
  { label: "Lecture Hall", value: "Lecture Hall" },
  { label: "Conference Room", value: "Conference Room" },
  { label: "Quiet Room", value: "Quiet Room" },
  { label: "Instructional Room", value: "Instructional Room" },
  { label: "Computing / General-Purpose Lab", value: "Computing / General-Purpose Lab" },
  { label: "Specialist Laboratory / Workshop", value: "Specialist Laboratory / Workshop" },
  { label: "Auditorium", value: "Auditorium" },
  { label: "Common / Dining Area", value: "Common / Dining Area" },
  { label: "Library", value: "Library" },
];

const SESSION_TYPE_OPTIONS = [
  { label: "Lecture", value: "Lecture" },
  { label: "Practical", value: "Practical" },
  { label: "Tutorial", value: "Tutorial" },
  { label: "Seminar", value: "Seminar" },
  { label: "Project", value: "Project" },
  { label: "Other", value: "Other" },
];

export const adminResources = {
  users: {
    resource: "user-accounts",
    title: "User accounts",
    description: "Create logins and assign roles. To link a Teacher or Student login to a profile, edit the account and pick the teacher or student record. Admin controls every resource, teachers get preferences, students view their timetable.",
    singular: "user account",
    searchKeys: ["email", "role"],
    columns: [
      { key: "id", label: "ID", format: "muted" },
      { key: "email", label: "Email", format: "strong" },
      { key: "role", label: "Role", format: "role" },
      { key: "teacher_id", label: "Teacher ID", format: "muted" },
      { key: "student_id", label: "Student ID", format: "muted" },
      { key: "is_active", label: "Active", format: "bool" },
      { key: "last_login", label: "Last login", format: "datetime" },
    ],
    fields: [
      {
        name: "email",
        label: "Email",
        type: "email",
        requiredOnCreate: true,
        requiredOnEdit: true,
        full: true,
        help: "The user gets an email with a one-time link to set the password. Then they sign in with email and password.",
      },
      {
        name: "role",
        label: "Role",
        type: "select",
        options: [
          { label: "Admin", value: "Admin" },
          { label: "Teacher", value: "Teacher" },
          { label: "Student", value: "Student" },
        ],
        requiredOnCreate: true,
        requiredOnEdit: true,
      },
      {
        name: "password",
        label: "Password",
        type: "password",
        editOnly: true,
        help: "Optional. Minimum 8 characters. Leave empty to keep the current password.",
      },
      {
        name: "teacher_id",
        label: "Linked teacher",
        type: "select",
        editOnly: true,
        optionsResource: "teachers",
        optionLabel: (row) => `${row.full_name} (#${row.id} · ${row.employee_id})`,
        help: "Teacher accounts only. Pick the teacher profile for this login. Leave empty for no link.",
      },
      {
        name: "student_id",
        label: "Linked student",
        type: "select",
        editOnly: true,
        optionsResource: "students",
        optionLabel: (row) => `${row.full_name} (#${row.id} · ${row.student_number})`,
        help: "Student accounts only. Pick the student profile for this login. Leave empty for no link.",
      },
      { name: "is_active", label: "Account is active", type: "checkbox", editOnly: true, defaultValue: true },
    ],
  },
  teachers: {
    resource: "teachers",
    title: "Teachers",
    description: "Teacher profiles. Link a teacher profile to a Teacher account from User accounts.",
    singular: "teacher",
    searchKeys: ["full_name", "employee_id", "email", "designation"],
    columns: [
      { key: "id", label: "ID", format: "muted" },
      { key: "employee_id", label: "Employee ID" },
      { key: "full_name", label: "Full name", format: "strong" },
      { key: "email", label: "Email", format: "muted" },
      { key: "designation", label: "Designation" },
      { key: "specialization", label: "Specialization", format: "muted" },
      { key: "is_active", label: "Active", format: "bool" },
    ],
    fields: [
      { name: "employee_id", label: "Employee ID", requiredOnCreate: true, requiredOnEdit: true },
      { name: "full_name", label: "Full name", requiredOnCreate: true, requiredOnEdit: true },
      { name: "email", label: "Email", type: "email", requiredOnCreate: true, requiredOnEdit: true },
      { name: "phone", label: "Phone" },
      { name: "department_id", label: "Department ID", type: "number" },
      { name: "designation", label: "Designation", placeholder: "Assistant Professor" },
      { name: "qualification", label: "Qualification" },
      { name: "specialization", label: "Specialization", type: "textarea", full: true },
      { name: "is_active", label: "Active", type: "checkbox", defaultValue: true },
    ],
  },
  students: {
    resource: "students",
    title: "Students",
    description: "Student profiles grouped by cohort. Link a student profile to a Student account from User accounts.",
    singular: "student",
    searchKeys: ["full_name", "student_number", "email"],
    columns: [
      { key: "id", label: "ID", format: "muted" },
      { key: "student_number", label: "Student number" },
      { key: "full_name", label: "Full name", format: "strong" },
      { key: "cohort_id", label: "Cohort ID", format: "muted" },
      { key: "email", label: "Email", format: "muted" },
      { key: "is_active", label: "Active", format: "bool" },
    ],
    fields: [
      { name: "student_number", label: "Student number", requiredOnCreate: true, requiredOnEdit: true },
      { name: "full_name", label: "Full name", requiredOnCreate: true, requiredOnEdit: true },
      { name: "cohort_id", label: "Cohort ID", type: "number", requiredOnCreate: true, requiredOnEdit: true },
      { name: "email", label: "Email", type: "email" },
      { name: "phone", label: "Phone" },
      { name: "is_active", label: "Active", type: "checkbox", defaultValue: true },
    ],
  },
  courses: {
    resource: "courses",
    title: "Courses",
    description: "Course catalogue. Total credits must equal theory plus practical credits.",
    singular: "course",
    searchKeys: ["code", "title", "course_type"],
    columns: [
      { key: "id", label: "ID", format: "muted" },
      { key: "code", label: "Code", format: "strong" },
      { key: "title", label: "Title" },
      { key: "course_type", label: "Type", format: "badge" },
      { key: "credit_hours", label: "Credits" },
      { key: "theory_credit_hours", label: "Theory" },
      { key: "practical_credit_hours", label: "Practical" },
      { key: "is_active", label: "Active", format: "bool" },
    ],
    fields: [
      { name: "code", label: "Course code", requiredOnCreate: true, requiredOnEdit: true, placeholder: "CS101" },
      { name: "title", label: "Title", requiredOnCreate: true, requiredOnEdit: true, full: true },
      { name: "description", label: "Description", type: "textarea", full: true },
      { name: "credit_hours", label: "Total credits", type: "number", requiredOnCreate: true, requiredOnEdit: true },
      { name: "theory_credit_hours", label: "Theory credits", type: "number", requiredOnCreate: true, requiredOnEdit: true },
      { name: "practical_credit_hours", label: "Practical credits", type: "number", requiredOnCreate: true, requiredOnEdit: true },
      { name: "course_type", label: "Course type", requiredOnCreate: true, requiredOnEdit: true, placeholder: "Core / Elective" },
      { name: "is_active", label: "Active", type: "checkbox", defaultValue: true },
    ],
  },
  rooms: {
    resource: "rooms",
    title: "Rooms",
    description: "Rooms available for scheduled sessions. Leave capacity empty when the capacity is not published.",
    singular: "room",
    searchKeys: ["room_number", "name", "building", "room_type", "lab_in_charge"],
    columns: [
      { key: "id", label: "ID", format: "muted" },
      { key: "room_number", label: "Room", format: "strong" },
      { key: "name", label: "Name" },
      { key: "building", label: "Building" },
      { key: "room_type", label: "Type", format: "badge" },
      { key: "capacity", label: "Capacity" },
      { key: "system_count", label: "Systems" },
      { key: "lab_in_charge", label: "Lab in charge", format: "muted" },
      { key: "floor", label: "Floor", format: "muted" },
      { key: "is_active", label: "Active", format: "bool" },
    ],
    fields: [
      { name: "room_number", label: "Room number", requiredOnCreate: true, requiredOnEdit: true },
      { name: "building", label: "Building", requiredOnCreate: true, requiredOnEdit: true },
      {
        name: "room_type",
        label: "Room type",
        type: "select",
        options: ROOM_TYPE_OPTIONS,
        requiredOnCreate: true,
        requiredOnEdit: true,
      },
      { name: "name", label: "Name", placeholder: "Computing Lab-1 (CL1)" },
      { name: "capacity", label: "Capacity", type: "number", help: "Leave empty when the capacity is not published." },
      { name: "floor", label: "Floor", type: "number" },
      { name: "description", label: "Purpose of use", type: "textarea", full: true },
      { name: "equipment", label: "Equipment", type: "textarea", full: true },
      { name: "other_facilities", label: "Other facilities", type: "textarea", full: true },
      { name: "lab_in_charge", label: "Lab in charge" },
      { name: "system_count", label: "Systems", type: "number", help: "Workstation count. This is not room capacity." },
      { name: "capacity_note", label: "Capacity note", type: "textarea", full: true },
      { name: "is_active", label: "Active", type: "checkbox", defaultValue: true },
    ],
  },
  timeSlots: {
    resource: "time-slots",
    title: "Time slots",
    description: "One-hour slots between 08:30 and 17:30, Monday to Saturday.",
    singular: "time slot",
    searchKeys: ["label"],
    columns: [
      { key: "id", label: "ID", format: "muted" },
      { key: "day_of_week", label: "Day", format: "day" },
      { key: "label", label: "Label", format: "strong" },
      { key: "start_time", label: "Start", format: "time" },
      { key: "end_time", label: "End", format: "time" },
      { key: "is_active", label: "Active", format: "bool" },
    ],
    fields: [
      { name: "day_of_week", label: "Day", type: "select", options: DAY_OPTIONS, requiredOnCreate: true, requiredOnEdit: true },
      { name: "label", label: "Label", requiredOnCreate: true, requiredOnEdit: true, placeholder: "Period 1" },
      { name: "start_time", label: "Start time", type: "time", requiredOnCreate: true, requiredOnEdit: true },
      { name: "end_time", label: "End time", type: "time", requiredOnCreate: true, requiredOnEdit: true },
      { name: "is_active", label: "Active", type: "checkbox", defaultValue: true },
    ],
  },
  terms: {
    resource: "academic-terms",
    title: "Academic terms",
    description: "Terms used by timetables, course offerings and registrations.",
    singular: "academic term",
    searchKeys: ["name", "code", "academic_year", "term_type"],
    columns: [
      { key: "id", label: "ID", format: "muted" },
      { key: "code", label: "Code", format: "strong" },
      { key: "name", label: "Name" },
      { key: "academic_year", label: "Year" },
      { key: "term_type", label: "Type", format: "badge" },
      { key: "start_date", label: "Start" },
      { key: "end_date", label: "End" },
      { key: "is_active", label: "Active", format: "bool" },
    ],
    fields: [
      { name: "name", label: "Term name", requiredOnCreate: true, requiredOnEdit: true },
      { name: "code", label: "Term code", requiredOnCreate: true, requiredOnEdit: true, placeholder: "2026-FALL" },
      { name: "academic_year", label: "Academic year", requiredOnCreate: true, requiredOnEdit: true, placeholder: "2026-2027" },
      {
        name: "term_type",
        label: "Term type",
        type: "select",
        options: [
          { label: "Fall", value: "Fall" },
          { label: "Spring", value: "Spring" },
          { label: "Summer", value: "Summer" },
        ],
        requiredOnCreate: true,
        requiredOnEdit: true,
      },
      { name: "start_date", label: "Start date", type: "date", requiredOnCreate: true, requiredOnEdit: true },
      { name: "end_date", label: "End date", type: "date", requiredOnCreate: true, requiredOnEdit: true },
      { name: "is_active", label: "Active", type: "checkbox", defaultValue: true },
    ],
  },
  timetables: {
    resource: "timetables",
    title: "Timetables",
    description: "Timetable versions per term. Only Published timetables are visible to teachers and students.",
    singular: "timetable",
    searchKeys: ["name", "status"],
    columns: [
      { key: "id", label: "ID", format: "muted" },
      { key: "name", label: "Name", format: "strong" },
      { key: "academic_term_id", label: "Term ID", format: "muted" },
      { key: "version_number", label: "Version" },
      { key: "status", label: "Status", format: "status" },
      { key: "generated_at", label: "Generated at", format: "datetime" },
    ],
    fields: [
      {
        name: "academic_term_id",
        label: "Academic term",
        type: "select",
        optionsResource: "academic-terms",
        optionLabel: (row) => `${row.name} (${row.code})`,
        requiredOnCreate: true,
        requiredOnEdit: true,
        full: true,
      },
      { name: "name", label: "Timetable name", requiredOnCreate: true, requiredOnEdit: true, full: true },
      { name: "version_number", label: "Version number", type: "number", requiredOnCreate: true, requiredOnEdit: true, defaultValue: 1 },
      {
        name: "status",
        label: "Status",
        type: "select",
        options: [
          { label: "Draft", value: "Draft" },
          { label: "Published", value: "Published" },
          { label: "Archived", value: "Archived" },
        ],
        requiredOnCreate: true,
        requiredOnEdit: true,
        defaultValue: "Draft",
      },
    ],
  },
  sessions: {
    resource: "scheduled-sessions",
    title: "Scheduled sessions",
    description: "Class sessions placed on a timetable. Sessions must stay between 08:30 and 17:30.",
    singular: "session",
    searchKeys: ["session_type"],
    columns: [
      { key: "id", label: "ID", format: "muted" },
      { key: "timetable_id", label: "Timetable", format: "muted" },
      { key: "course_offering_id", label: "Offering", format: "muted" },
      { key: "teaching_assignment_id", label: "Assignment", format: "muted" },
      { key: "room_id", label: "Room", format: "muted" },
      { key: "day_of_week", label: "Day", format: "day" },
      { key: "start_time", label: "Start", format: "time" },
      { key: "end_time", label: "End", format: "time" },
      { key: "session_type", label: "Type", format: "badge" },
    ],
    fields: [
      {
        name: "timetable_id",
        label: "Timetable",
        type: "select",
        optionsResource: "timetables",
        optionLabel: (row) => `#${row.id} ${row.name} (${row.status})`,
        requiredOnCreate: true,
        requiredOnEdit: true,
      },
      {
        name: "course_offering_id",
        label: "Course offering",
        type: "select",
        optionsResource: "course-offerings",
        optionLabel: (row) => `Offering #${row.id} · cohort ${row.cohort_id}`,
        requiredOnCreate: true,
        requiredOnEdit: true,
      },
      {
        name: "teaching_assignment_id",
        label: "Teaching assignment",
        type: "select",
        optionsResource: "teaching-assignments",
        optionLabel: (row) => `#${row.id} · teacher ${row.teacher_id} (${row.role})`,
      },
      {
        name: "room_id",
        label: "Room",
        type: "select",
        optionsResource: "rooms",
        optionLabel: (row) => `${row.building} · ${row.room_number} (${row.room_type})`,
      },
      { name: "day_of_week", label: "Day", type: "select", options: DAY_OPTIONS, requiredOnCreate: true, requiredOnEdit: true },
      { name: "session_type", label: "Session type", type: "select", options: SESSION_TYPE_OPTIONS, requiredOnCreate: true, requiredOnEdit: true },
      { name: "start_time", label: "Start time", type: "time", requiredOnCreate: true, requiredOnEdit: true },
      { name: "end_time", label: "End time", type: "time", requiredOnCreate: true, requiredOnEdit: true },
    ],
  },
  preferences: {
    resource: "teacher-preferences",
    title: "Teacher preferences",
    description: "Preferences submitted by teachers. Each teacher has one preference record.",
    singular: "teacher preference",
    searchKeys: ["notes", "preferred_period"],
    columns: [
      { key: "id", label: "ID", format: "muted" },
      { key: "teacher_id", label: "Teacher", format: "strong" },
      { key: "preferred_period", label: "Preferred period", format: "badge" },
      { key: "max_daily_hours", label: "Max daily hours" },
      { key: "avoid_consecutive_classes", label: "Avoid consecutive", format: "bool" },
      { key: "prefer_consecutive_classes", label: "Prefer consecutive", format: "bool" },
      { key: "notes", label: "Notes", format: "muted" },
    ],
    fields: [
      {
        name: "teacher_id",
        label: "Teacher",
        type: "select",
        optionsResource: "teachers",
        optionLabel: (row) => `${row.full_name} (#${row.id})`,
        requiredOnCreate: true,
        requiredOnEdit: true,
      },
      {
        name: "preferred_period",
        label: "Preferred period",
        type: "select",
        options: PERIOD_OPTIONS,
        requiredOnCreate: true,
        requiredOnEdit: true,
        defaultValue: "Any",
      },
      { name: "max_daily_hours", label: "Max daily hours", type: "number", placeholder: "e.g. 4" },
      { name: "avoid_consecutive_classes", label: "Avoid consecutive classes", type: "checkbox" },
      { name: "prefer_consecutive_classes", label: "Prefer consecutive classes", type: "checkbox" },
      { name: "notes", label: "Notes", type: "textarea", full: true },
    ],
  },
} satisfies Record<string, ResourceConfig>;

export type AdminResourceName = keyof typeof adminResources;
