import { useEffect, useMemo, useState, type ReactNode } from "react";
import {
  Bell,
  CalendarDays,
  ChartColumn,
  ChevronDown,
  Database,
  GraduationCap,
  LayoutDashboard,
  LogOut,
  Menu,
  Moon,
  School,
  Search,
  Settings2,
  Sparkles,
  Sun,
  UsersRound,
  X,
  type LucideIcon,
} from "lucide-react";
import { BASELINE, initialClasses, initialLessons, initialStudents, initialTeachers } from "./data";
import { useStoredState } from "./hooks";
import { ClassModal, ConfirmDialog, LessonModal, StudentModal, TeacherModal } from "./modals";
import Classes from "./pages/Classes";
import Dashboard from "./pages/Dashboard";
import LiveApi from "./pages/LiveApi";
import Reports from "./pages/Reports";
import Settings from "./pages/Settings";
import Students from "./pages/Students";
import Teachers from "./pages/Teachers";
import Timetable from "./pages/Timetable";
import type { Classroom, Lesson, PageId, Student, Teacher, ToastMessage, ToastTone } from "./types";
import { Avatar, Toasts } from "./ui";

const PAGE_META: Record<PageId, { label: string; icon: LucideIcon }> = {
  dashboard: { label: "Panel", icon: LayoutDashboard },
  students: { label: "Şagirdlər", icon: UsersRound },
  teachers: { label: "Müəllimlər", icon: GraduationCap },
  classes: { label: "Siniflər", icon: School },
  timetable: { label: "Dərs cədvəli", icon: CalendarDays },
  reports: { label: "Hesabatlar", icon: ChartColumn },
  api: { label: "Canlı API", icon: Database },
  settings: { label: "Parametrlər", icon: Settings2 },
};

const PAGE_IDS = Object.keys(PAGE_META) as PageId[];

function initialPage(): PageId {
  const hash = window.location.hash.replace("#", "");
  return PAGE_IDS.includes(hash as PageId) ? (hash as PageId) : "dashboard";
}

function NavButton({ id, page, onNavigate, children }: { id: PageId; page: PageId; onNavigate: (id: PageId) => void; children: ReactNode }) {
  const Icon = PAGE_META[id].icon;
  return (
    <button
      className={`nav-item ${page === id ? "is-active" : ""}`}
      type="button"
      aria-current={page === id ? "page" : undefined}
      onClick={() => onNavigate(id)}
    >
      <Icon size={18} strokeWidth={1.9} />
      <span>{children}</span>
      {page === id && <i className="nav-active-dot" />}
    </button>
  );
}

export default function App() {
  const [page, setPage] = useState<PageId>(initialPage);
  const [studentSearch, setStudentSearch] = useState("");
  const [classPreset, setClassPreset] = useState<string | undefined>(undefined);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [theme, setTheme] = useStoredState<"light" | "dark">("mekteb-demo-theme", "light");

  const [students, setStudents] = useStoredState<Student[]>("mekteb-demo-students-v1", initialStudents);
  const [teachers, setTeachers] = useStoredState<Teacher[]>("mekteb-demo-teachers-v1", initialTeachers);
  const [classes, setClasses] = useStoredState<Classroom[]>("mekteb-demo-classes-v1", initialClasses);
  const [lessons, setLessons] = useStoredState<Lesson[]>("mekteb-demo-lessons-v1", initialLessons);

  const [toasts, setToasts] = useState<ToastMessage[]>([]);
  const [studentModal, setStudentModal] = useState<{ student?: Student } | null>(null);
  const [teacherModal, setTeacherModal] = useState<{ teacher?: Teacher } | null>(null);
  const [classModal, setClassModal] = useState<{ classroom?: Classroom } | null>(null);
  const [lessonModal, setLessonModal] = useState<{ lesson?: Lesson; preset?: { className?: string; day?: number; period?: number } } | null>(null);
  const [confirmDialog, setConfirmDialog] = useState<{ title: string; message: string; confirmLabel?: string; onConfirm: () => void } | null>(null);

  const counts = useMemo(
    () => ({
      students: BASELINE.students + (students.length - initialStudents.length),
      teachers: BASELINE.teachers + (teachers.length - initialTeachers.length),
      classes: BASELINE.classes + (classes.length - initialClasses.length),
      lessons: BASELINE.lessons + (lessons.length - initialLessons.length),
    }),
    [students.length, teachers.length, classes.length, lessons.length],
  );

  useEffect(() => {
    document.title = `${PAGE_META[page].label} — Məktəb ERP Demo`;
    document.documentElement.setAttribute("data-theme", theme);
  }, [page, theme]);

  useEffect(() => {
    const onHash = () => setPage(initialPage());
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);

  function notify(title: string, tone: ToastTone = "success", detail?: string) {
    const id = Date.now() + Math.random();
    setToasts((prev) => [...prev, { id, title, tone, detail }]);
    window.setTimeout(() => setToasts((prev) => prev.filter((t) => t.id !== id)), 4200);
  }

  function go(next: PageId) {
    setPage(next);
    setSidebarOpen(false);
    window.history.replaceState(null, "", `#${next}`);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function goToStudents(className?: string) {
    setClassPreset(className);
    go("students");
  }

  function saveStudent(student: Student) {
    const exists = students.some((s) => s.id === student.id);
    setStudents((prev) => (exists ? prev.map((s) => (s.id === student.id ? student : s)) : [student, ...prev]));
    notify(exists ? "Şagird yeniləndi" : "Şagird əlavə edildi", "success", `${student.firstName} ${student.lastName} · ${student.className}`);
  }

  function requestDeleteStudent(student: Student) {
    setConfirmDialog({
      title: "Şagird silinsin?",
      message: `${student.firstName} ${student.lastName} (${student.id}) demo siyahıdan silinəcək.`,
      confirmLabel: "Sil",
      onConfirm: () => {
        setStudents((prev) => prev.filter((s) => s.id !== student.id));
        notify("Şagird silindi", "info", `${student.firstName} ${student.lastName}`);
      },
    });
  }

  function saveTeacher(teacher: Teacher) {
    const exists = teachers.some((t) => t.id === teacher.id);
    setTeachers((prev) => (exists ? prev.map((t) => (t.id === teacher.id ? teacher : t)) : [teacher, ...prev]));
    notify(exists ? "Müəllim yeniləndi" : "Müəllim əlavə edildi", "success", teacher.fullName);
  }

  function requestDeleteTeacher(teacher: Teacher) {
    setConfirmDialog({
      title: "Müəllim silinsin?",
      message: `${teacher.fullName} demo müəllim siyahısından silinəcək.`,
      confirmLabel: "Sil",
      onConfirm: () => {
        setTeachers((prev) => prev.filter((t) => t.id !== teacher.id));
        notify("Müəllim silindi", "info", teacher.fullName);
      },
    });
  }

  function saveClass(classroom: Classroom) {
    const exists = classes.some((c) => c.id === classroom.id);
    setClasses((prev) => (exists ? prev.map((c) => (c.id === classroom.id ? classroom : c)) : [...prev, classroom]));
    notify(exists ? "Sinif yeniləndi" : "Sinif əlavə edildi", "success", classroom.name);
  }

  function requestDeleteClass(classroom: Classroom) {
    setConfirmDialog({
      title: "Sinif silinsin?",
      message: `${classroom.name} sinfi demo siyahıdan silinəcək.`,
      confirmLabel: "Sil",
      onConfirm: () => {
        setClasses((prev) => prev.filter((c) => c.id !== classroom.id));
        notify("Sinif silindi", "info", classroom.name);
      },
    });
  }

  function saveLesson(lesson: Lesson): boolean {
    const conflict = lessons.find((l) => l.id !== lesson.id && l.className === lesson.className && l.day === lesson.day && l.period === lesson.period);
    if (conflict) {
      notify("Bu xanada artıq dərs var", "danger", `${conflict.subject} · ${conflict.teacher}`);
      return false;
    }
    const exists = lessons.some((l) => l.id === lesson.id);
    setLessons((prev) => (exists ? prev.map((l) => (l.id === lesson.id ? lesson : l)) : [...prev, lesson]));
    notify(exists ? "Dərs yeniləndi" : "Dərs əlavə edildi", "success", `${lesson.className} · ${lesson.subject}`);
    return true;
  }

  function requestDeleteLesson(lesson: Lesson) {
    setLessonModal(null);
    setConfirmDialog({
      title: "Dərs silinsin?",
      message: `${lesson.className} sinfi üçün ${lesson.subject} dərsi cədvəldən silinəcək.`,
      confirmLabel: "Sil",
      onConfirm: () => {
        setLessons((prev) => prev.filter((l) => l.id !== lesson.id));
        notify("Dərs silindi", "info", `${lesson.className} · ${lesson.subject}`);
      },
    });
  }

  function resetDemo() {
    setConfirmDialog({
      title: "Demo məlumatı sıfırlansın?",
      message: "Bütün şagird, müəllim, sinif və dərs dəyişiklikləri ilkin vəziyyətə qaytarılacaq.",
      confirmLabel: "Sıfırla",
      onConfirm: () => {
        setStudents(initialStudents);
        setTeachers(initialTeachers);
        setClasses(initialClasses);
        setLessons(initialLessons);
        setStudentSearch("");
        setClassPreset(undefined);
        notify("Demo məlumatı sıfırlandı", "success");
      },
    });
  }

  function download(filename: string, content: string, mime = "text/csv;charset=utf-8") {
    const blob = new Blob(["\uFEFF", content], { type: mime });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
  }

  function csvCell(value: string | number): string {
    return `"${String(value).replaceAll('"', '""')}"`;
  }

  function exportStudents() {
    const header = ["ID", "Ad", "Soyad", "Sinif", "Status", "E-poçt", "Telefon", "Valideyn", "Davamiyyət", "Orta bal"];
    const rows = students.map((s) => [s.id, s.firstName, s.lastName, s.className, s.status, s.email, s.phone, s.guardian, s.attendance, s.average]);
    download("mekteb-erp-sagirdler.csv", [header, ...rows].map((r) => r.map(csvCell).join(";")).join("\n"));
    notify("CSV hazırdır", "success", "mekteb-erp-sagirdler.csv yükləndi");
  }

  function exportTimetable() {
    const header = ["Sinif", "Gün", "Saat", "Fənn", "Müəllim", "Otaq"];
    const dayNames = ["Bazar ertəsi", "Çərşənbə axşamı", "Çərşənbə", "Cümə axşamı", "Cümə"];
    const rows = lessons.map((l) => [l.className, dayNames[l.day], l.period, l.subject, l.teacher, l.room]);
    download("mekteb-erp-ders-cedveli.csv", [header, ...rows].map((r) => r.map(csvCell).join(";")).join("\n"));
    notify("CSV hazırdır", "success", "mekteb-erp-ders-cedveli.csv yükləndi");
  }

  function openNewLesson(preset?: { className?: string; day?: number; period?: number }) {
    setLessonModal({ preset });
  }

  return (
    <div className={`demo-root ${sidebarOpen ? "sidebar-open" : ""}`}>
      <a className="skip-link" href="#main-content">Məzmuna keç</a>
      <button className="sidebar-scrim" type="button" onClick={() => setSidebarOpen(false)} aria-label="Menyunu bağla" />

      <aside className="sidebar" aria-label="Əsas naviqasiya">
        <div className="brand">
          <span className="brand-mark"><GraduationCap size={21} /></span>
          <span><strong>Məktəb ERP</strong><small>Frontend nümunəsi</small></span>
          <button className="sidebar-x" type="button" onClick={() => setSidebarOpen(false)} aria-label="Menyunu bağla"><X size={18} /></button>
        </div>

        <button className="school-switch" type="button" title="Demo iş sahəsi">
          <span className="school-dot">M</span>
          <span><small>İş sahəsi</small><strong>Məktəb 132</strong></span>
          <ChevronDown size={14} />
        </button>

        <p className="nav-label">İdarəetmə</p>
        <nav className="nav-group"><NavButton id="dashboard" page={page} onNavigate={go}>Panel</NavButton></nav>

        <p className="nav-label">Tədris</p>
        <nav className="nav-group">
          <NavButton id="students" page={page} onNavigate={go}>Şagirdlər</NavButton>
          <NavButton id="teachers" page={page} onNavigate={go}>Müəllimlər</NavButton>
          <NavButton id="classes" page={page} onNavigate={go}>Siniflər</NavButton>
          <NavButton id="timetable" page={page} onNavigate={go}>Dərs cədvəli</NavButton>
        </nav>

        <p className="nav-label">Analitika</p>
        <nav className="nav-group">
          <NavButton id="reports" page={page} onNavigate={go}>Hesabatlar</NavButton>
          <NavButton id="api" page={page} onNavigate={go}>Canlı API</NavButton>
          <NavButton id="settings" page={page} onNavigate={go}>Parametrlər</NavButton>
        </nav>

        <div className="sidebar-spacer" />
        <div className="sidebar-card">
          <span className="sidebar-card-icon"><Sparkles size={16} /></span>
          <div><strong>Bu bir UI nümunəsidir</strong><span>React 19 · Vite 8 · TypeScript</span></div>
        </div>
        <a className="sidebar-back" href="/login"><LogOut size={16} /> Flask tətbiqinə qayıt</a>
      </aside>

      <div className="workspace">
        <header className="topbar">
          <button className="icon-btn menu-toggle" type="button" onClick={() => setSidebarOpen(true)} aria-label="Menyunu aç"><Menu size={19} /></button>
          <div className="topbar-title">
            <span>İdarəetmə</span>
            <strong>{PAGE_META[page].label}</strong>
          </div>
          <label className="global-search">
            <Search size={17} />
            <span className="sr-only">Sürətli axtarış</span>
            <input
              value={studentSearch}
              onChange={(event) => {
                setStudentSearch(event.target.value);
                if (page !== "students") go("students");
              }}
              placeholder="Şagird axtar…"
            />
            <kbd>⌘ K</kbd>
          </label>
          <div className="topbar-actions">
            <details className="bell-menu">
              <summary className="icon-btn bell-btn" aria-label="Bildirişlər">
                <Bell size={18} /><span className="bell-dot" />
              </summary>
              <div className="bell-pop">
                <div className="bell-head"><strong>Bildirişlər</strong><span>3 yeni</span></div>
                <div className="bell-row"><i className="bell-tone mint" /><span><b>Ayan Məmmədova əlavə olundu</b><small>12 dəqiqə əvvəl</small></span></div>
                <div className="bell-row"><i className="bell-tone gold" /><span><b>7D üçün yeni dərs yaradıldı</b><small>1 saat əvvəl</small></span></div>
                <div className="bell-row"><i className="bell-tone violet" /><span><b>Hesabat hazırdır</b><small>Bu gün, 09:40</small></span></div>
              </div>
            </details>
            <button
              className="icon-btn"
              type="button"
              onClick={() => setTheme(theme === "light" ? "dark" : "light")}
              aria-label={theme === "light" ? "Qaranlıq temaya keç" : "İşıqlı temaya keç"}
              title={theme === "light" ? "Qaranlıq tema" : "İşıqlı tema"}
            >
              {theme === "light" ? <Moon size={18} /> : <Sun size={18} />}
            </button>
            <div className="profile-chip">
              <Avatar name="Aysel Əliyeva" size="sm" tone="mint" />
              <span><strong>Aysel Əliyeva</strong><small>Məktəb direktoru</small></span>
            </div>
          </div>
        </header>

        <main id="main-content" className="main-content" tabIndex={-1}>
          <div className="page-switch" key={page}>
            {page === "dashboard" && (
              <Dashboard
                counts={counts} students={students} lessons={lessons}
                onNewStudent={() => setStudentModal({})}
                onNewLesson={() => openNewLesson()}
                onReport={() => go("reports")}
                go={go}
              />
            )}
            {page === "students" && (
              <Students
                students={students} classes={classes} query={studentSearch} onQueryChange={setStudentSearch}
                classPreset={classPreset}
                onAdd={() => setStudentModal({})}
                onEdit={(student) => setStudentModal({ student })}
                onDelete={requestDeleteStudent}
                onExport={exportStudents}
              />
            )}
            {page === "teachers" && (
              <Teachers teachers={teachers} onAdd={() => setTeacherModal({})} onEdit={(teacher) => setTeacherModal({ teacher })} onDelete={requestDeleteTeacher} />
            )}
            {page === "classes" && (
              <Classes classes={classes} onAdd={() => setClassModal({})} onEdit={(classroom) => setClassModal({ classroom })} onDelete={requestDeleteClass} onViewStudents={goToStudents} />
            )}
            {page === "timetable" && (
              <Timetable lessons={lessons} classes={classes} onAdd={openNewLesson} onEdit={(lesson) => setLessonModal({ lesson })} />
            )}
            {page === "reports" && (
              <Reports students={students} lessons={lessons} counts={counts} onExportStudents={exportStudents} onExportTimetable={exportTimetable} />
            )}
            {page === "api" && <LiveApi />}
            {page === "settings" && <Settings theme={theme} onTheme={setTheme} onReset={resetDemo} />}
          </div>
        </main>
        <footer className="demo-footer">
          <span>Məktəb ERP · React frontend nümunəsi</span><span>React 19 · Vite 8 · TypeScript 7</span>
        </footer>
      </div>

      {studentModal && <StudentModal student={studentModal.student} classes={classes} onClose={() => setStudentModal(null)} onSubmit={saveStudent} />}
      {teacherModal && <TeacherModal teacher={teacherModal.teacher} onClose={() => setTeacherModal(null)} onSubmit={saveTeacher} />}
      {classModal && <ClassModal classroom={classModal.classroom} onClose={() => setClassModal(null)} onSubmit={saveClass} />}
      {lessonModal && (
        <LessonModal
          lesson={lessonModal.lesson} preset={lessonModal.preset} classes={classes} teachers={teachers}
          onClose={() => setLessonModal(null)} onSubmit={saveLesson}
          onDelete={lessonModal.lesson ? requestDeleteLesson : undefined}
        />
      )}
      {confirmDialog && (
        <ConfirmDialog
          title={confirmDialog.title} message={confirmDialog.message} confirmLabel={confirmDialog.confirmLabel}
          onConfirm={confirmDialog.onConfirm} onClose={() => setConfirmDialog(null)}
        />
      )}
      <Toasts toasts={toasts} onDismiss={(id) => setToasts((prev) => prev.filter((t) => t.id !== id))} />
    </div>
  );
}
