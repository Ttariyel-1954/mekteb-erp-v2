import type { Classroom, Lesson, Student, StudentStatus, Teacher } from "./types";

export const STATUS_LABELS: Record<StudentStatus, string> = {
  active: "Aktiv",
  inactive: "Deaktiv",
  graduated: "Məzun",
};

export const WEEK_SHORT = ["B.e", "Ç.a", "Ç", "C.a", "C"];
export const WEEK_LONG = ["Bazar ertəsi", "Çərşənbə axşamı", "Çərşənbə", "Cümə axşamı", "Cümə"];
export const PERIODS = [1, 2, 3, 4, 5, 6, 7, 8];
export const PERIOD_TIMES = ["08:30", "09:20", "10:20", "11:10", "12:10", "13:00", "13:50", "14:40"];

export const SUBJECTS = [
  "Riyaziyyat", "Fizika", "Kimya", "Biologiya", "Tarix", "Coğrafiya",
  "Azərbaycan dili", "Ədəbiyyat", "İngilis dili", "Rus dili", "İnformatika", "Fiziki tərbiyə",
];

export const initialStudents: Student[] = [
  { id: "SV-0001", firstName: "Ayan", lastName: "Məmmədova", className: "7D", status: "active", email: "ayan.m@example.az", phone: "+994 50 101 22 01", guardian: "Sevinc Məmmədova", attendance: 96, average: 4.8 },
  { id: "SV-0002", firstName: "Nihad", lastName: "Həsənov", className: "6B", status: "active", email: "nihad.h@example.az", phone: "+994 50 101 22 02", guardian: "Elçin Həsənov", attendance: 92, average: 4.3 },
  { id: "SV-0003", firstName: "Zeynəb", lastName: "Quliyeva", className: "11D", status: "active", email: "zeyneb.q@example.az", phone: "+994 50 101 22 03", guardian: "Afaq Quliyeva", attendance: 98, average: 4.9 },
  { id: "SV-0004", firstName: "Murad", lastName: "İsmayılov", className: "10C", status: "active", email: "murad.i@example.az", phone: "+994 50 101 22 04", guardian: "Rəşad İsmayılov", attendance: 88, average: 4.0 },
  { id: "SV-0005", firstName: "Nilay", lastName: "Rzayeva", className: "7D", status: "active", email: "nilay.r@example.az", phone: "+994 50 101 22 05", guardian: "Lalə Rzayeva", attendance: 95, average: 4.7 },
  { id: "SV-0006", firstName: "Tural", lastName: "Quliyev", className: "9A", status: "active", email: "tural.q@example.az", phone: "+994 50 101 22 06", guardian: "Namiq Quliyev", attendance: 84, average: 3.8 },
  { id: "SV-0007", firstName: "Fidan", lastName: "Abdullayeva", className: "8A", status: "active", email: "fidan.a@example.az", phone: "+994 50 101 22 07", guardian: "Gülnar Abdullayeva", attendance: 97, average: 4.6 },
  { id: "SV-0008", firstName: "Elvin", lastName: "Hüseynov", className: "11D", status: "active", email: "elvin.h@example.az", phone: "+994 50 101 22 08", guardian: "Vüqar Hüseynov", attendance: 91, average: 4.2 },
  { id: "SV-0009", firstName: "Səbinə", lastName: "Nəcəfova", className: "6B", status: "inactive", email: "sebine.n@example.az", phone: "+994 50 101 22 09", guardian: "İradə Nəcəfova", attendance: 79, average: 3.5 },
  { id: "SV-0010", firstName: "Kamran", lastName: "Şirinov", className: "10C", status: "active", email: "kamran.s@example.az", phone: "+994 50 101 22 10", guardian: "Əli Şirinov", attendance: 90, average: 4.1 },
  { id: "SV-0011", firstName: "Aysu", lastName: "Babayeva", className: "7D", status: "active", email: "aysu.b@example.az", phone: "+994 50 101 22 11", guardian: "Nərgiz Babayeva", attendance: 94, average: 4.5 },
  { id: "SV-0012", firstName: "Orxan", lastName: "Cəfərov", className: "9A", status: "graduated", email: "orxan.c@example.az", phone: "+994 50 101 22 12", guardian: "Rövşən Cəfərov", attendance: 87, average: 4.0 },
  { id: "SV-0013", firstName: "Lamiyə", lastName: "Süleymanova", className: "8A", status: "active", email: "lamiye.s@example.az", phone: "+994 50 101 22 13", guardian: "Şəbnəm Süleymanova", attendance: 99, average: 4.9 },
  { id: "SV-0014", firstName: "Rəvan", lastName: "Məlikov", className: "5A", status: "active", email: "ravan.m@example.az", phone: "+994 50 101 22 14", guardian: "Elnur Məlikov", attendance: 93, average: 4.4 },
];

export const initialTeachers: Teacher[] = [
  { id: "MT-001", fullName: "Rəna Əliyeva", subject: "Riyaziyyat", email: "rena.a@example.az", department: "Dəqiq elmlər", experience: 14 },
  { id: "MT-002", fullName: "Ramin Abbasov", subject: "Fizika", email: "ramin.a@example.az", department: "Dəqiq elmlər", experience: 9 },
  { id: "MT-003", fullName: "Nərmin Qasımova", subject: "İngilis dili", email: "nermin.q@example.az", department: "Xarici dillər", experience: 11 },
  { id: "MT-004", fullName: "Elçin Hüseynli", subject: "Tarix", email: "elcin.h@example.az", department: "Humanitar", experience: 16 },
  { id: "MT-005", fullName: "Günel Məlikova", subject: "Biologiya", email: "gunel.m@example.az", department: "Təbiət elmləri", experience: 7 },
  { id: "MT-006", fullName: "Tural Orucov", subject: "İnformatika", email: "tural.o@example.az", department: "Texnologiya", experience: 5 },
  { id: "MT-007", fullName: "Leyla Səmədova", subject: "Ədəbiyyat", email: "leyla.s@example.az", department: "Humanitar", experience: 12 },
  { id: "MT-008", fullName: "Kənan Əhmədov", subject: "Kimya", email: "kenan.a@example.az", department: "Təbiət elmləri", experience: 6 },
];

export const initialClasses: Classroom[] = [
  { id: "CL-7D", name: "7D", homeroom: "Rəna Əliyeva", students: 24, capacity: 28, floor: 2 },
  { id: "CL-6B", name: "6B", homeroom: "Nərmin Qasımova", students: 22, capacity: 26, floor: 1 },
  { id: "CL-8A", name: "8A", homeroom: "Leyla Səmədova", students: 26, capacity: 28, floor: 2 },
  { id: "CL-9A", name: "9A", homeroom: "Elçin Hüseynli", students: 23, capacity: 26, floor: 3 },
  { id: "CL-10C", name: "10C", homeroom: "Günel Məlikova", students: 25, capacity: 28, floor: 3 },
  { id: "CL-11D", name: "11D", homeroom: "Kənan Əhmədov", students: 21, capacity: 26, floor: 4 },
];

export const initialLessons: Lesson[] = [
  { id: "LS-001", day: 0, period: 1, className: "7D", subject: "Riyaziyyat", teacher: "Rəna Əliyeva", room: "204" },
  { id: "LS-002", day: 0, period: 2, className: "7D", subject: "Riyaziyyat", teacher: "Rəna Əliyeva", room: "204" },
  { id: "LS-003", day: 0, period: 4, className: "7D", subject: "İngilis dili", teacher: "Nərmin Qasımova", room: "112" },
  { id: "LS-004", day: 1, period: 2, className: "7D", subject: "Fizika", teacher: "Ramin Abbasov", room: "301" },
  { id: "LS-005", day: 1, period: 5, className: "7D", subject: "Tarix", teacher: "Elçin Hüseynli", room: "108" },
  { id: "LS-006", day: 2, period: 3, className: "7D", subject: "İnformatika", teacher: "Tural Orucov", room: "403" },
  { id: "LS-007", day: 2, period: 6, className: "7D", subject: "Ədəbiyyat", teacher: "Leyla Səmədova", room: "205" },
  { id: "LS-008", day: 3, period: 1, className: "7D", subject: "Kimya", teacher: "Kənan Əhmədov", room: "302" },
  { id: "LS-009", day: 3, period: 4, className: "7D", subject: "Biologiya", teacher: "Günel Məlikova", room: "207" },
  { id: "LS-010", day: 4, period: 1, className: "7D", subject: "Rus dili", teacher: "Nərmin Qasımova", room: "112" },
  { id: "LS-011", day: 4, period: 5, className: "7D", subject: "Coğrafiya", teacher: "Elçin Hüseynli", room: "108" },
  { id: "LS-012", day: 4, period: 7, className: "7D", subject: "Fiziki tərbiyə", teacher: "Ramin Abbasov", room: "İdman zalı" },
  { id: "LS-013", day: 0, period: 3, className: "8A", subject: "Riyaziyyat", teacher: "Rəna Əliyeva", room: "206" },
  { id: "LS-014", day: 2, period: 1, className: "8A", subject: "Ədəbiyyat", teacher: "Leyla Səmədova", room: "205" },
];

export const BASELINE = {
  students: 1000,
  teachers: 64,
  classes: 40,
  lessons: 1131,
};

export const ATTENDANCE = [
  { day: "B.e", value: 94 },
  { day: "Ç.a", value: 97 },
  { day: "Ç", value: 92 },
  { day: "C.a", value: 96 },
  { day: "C", value: 95 },
];

export const ACTIVITY = [
  { title: "Ayan Məmmədova qeydiyyata alındı", time: "12 dəqiqə əvvəl", tone: "mint" },
  { title: "7D üçün Riyaziyyat dərsi əlavə olundu", time: "1 saat əvvəl", tone: "gold" },
  { title: "Müəllim heyəti hesabatı yeniləndi", time: "Bu gün, 09:40", tone: "violet" },
  { title: "Sistem sağlamlıq yoxlaması: uğurlu", time: "Bu gün, 08:00", tone: "sky" },
];
