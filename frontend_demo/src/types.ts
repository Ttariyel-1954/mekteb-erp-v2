export type StudentStatus = "active" | "inactive" | "graduated";

export interface Student {
  id: string;
  firstName: string;
  lastName: string;
  className: string;
  status: StudentStatus;
  email: string;
  phone: string;
  guardian: string;
  attendance: number;
  average: number;
}

export interface Teacher {
  id: string;
  fullName: string;
  subject: string;
  email: string;
  department: string;
  experience: number;
}

export interface Classroom {
  id: string;
  name: string;
  homeroom: string;
  students: number;
  capacity: number;
  floor: number;
}

export interface Lesson {
  id: string;
  day: number;
  period: number;
  className: string;
  subject: string;
  teacher: string;
  room: string;
}

export type PageId =
  | "dashboard"
  | "students"
  | "teachers"
  | "classes"
  | "timetable"
  | "reports"
  | "api"
  | "settings";

export type ToastTone = "success" | "info" | "danger";

export interface ToastMessage {
  id: number;
  title: string;
  detail?: string;
  tone: ToastTone;
}
