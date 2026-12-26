import { useState, type FormEvent } from "react";
import { Check, Trash2 } from "lucide-react";
import { PERIODS, STATUS_LABELS, SUBJECTS, WEEK_LONG } from "./data";
import type { Classroom, Lesson, Student, StudentStatus, Teacher } from "./types";
import { Modal } from "./ui";

const classNames = ["5A", "6B", "7D", "8A", "9A", "10C", "11D"];

function newId(prefix: string): string {
  return `${prefix}-${Date.now().toString().slice(-6)}`;
}

function FormActions({ formId, onClose, danger, defaultLabel = "Yadda saxla" }: {
  formId: string;
  onClose: () => void;
  danger?: React.ReactNode;
  defaultLabel?: string;
}) {
  return (
    <>
      {danger}
      <button className="btn ghost" type="button" onClick={onClose}>Ləğv et</button>
      <button className="btn primary" type="submit" form={formId}><Check size={16} /> {defaultLabel}</button>
    </>
  );
}

export function StudentModal({
  student,
  classes,
  onClose,
  onSubmit,
}: {
  student?: Student;
  classes: Classroom[];
  onClose: () => void;
  onSubmit: (student: Student) => void;
}) {
  const [form, setForm] = useState<Student>(() =>
    student ?? {
      id: newId("SV"),
      firstName: "",
      lastName: "",
      className: classes[0]?.name ?? "7D",
      status: "active",
      email: "",
      phone: "",
      guardian: "",
      attendance: 95,
      average: 4.5,
    },
  );
  const [error, setError] = useState("");

  function setField<K extends keyof Student>(key: K, value: Student[K]) {
    setForm((prev) => ({ ...prev, [key]: value }));
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!form.firstName.trim() || !form.lastName.trim()) {
      setError("Ad və soyadı doldurun.");
      return;
    }
    if (form.attendance < 0 || form.attendance > 100) {
      setError("Davamiyyət 0–100 arasında olmalıdır.");
      return;
    }
    onSubmit({ ...form, firstName: form.firstName.trim(), lastName: form.lastName.trim() });
    onClose();
  }

  return (
    <Modal
      eyebrow={student ? "Şagird kartı" : "Yeni qeyd"}
      title={student ? `${student.firstName} ${student.lastName} — redaktə` : "Yeni şagird"}
      onClose={onClose}
      width="md"
      footer={<FormActions formId="student-form" onClose={onClose} />}
    >
      <form id="student-form" className="form-grid" onSubmit={submit}>
        <label className="field">
          <span>Ad *</span>
          <input value={form.firstName} onChange={(e) => setField("firstName", e.target.value)} autoFocus placeholder="Ayan" />
        </label>
        <label className="field">
          <span>Soyad *</span>
          <input value={form.lastName} onChange={(e) => setField("lastName", e.target.value)} placeholder="Məmmədova" />
        </label>
        <label className="field">
          <span>Sinif</span>
          <select value={form.className} onChange={(e) => setField("className", e.target.value)}>
            {classNames.map((name) => <option key={name}>{name}</option>)}
            {classes.filter((c) => !classNames.includes(c.name)).map((c) => <option key={c.id}>{c.name}</option>)}
          </select>
        </label>
        <label className="field">
          <span>Status</span>
          <select value={form.status} onChange={(e) => setField("status", e.target.value as StudentStatus)}>
            {(Object.keys(STATUS_LABELS) as StudentStatus[]).map((s) => <option key={s} value={s}>{STATUS_LABELS[s]}</option>)}
          </select>
        </label>
        <label className="field field-span-2">
          <span>E-poçt</span>
          <input type="email" value={form.email} onChange={(e) => setField("email", e.target.value)} placeholder="ad@example.az" />
        </label>
        <label className="field">
          <span>Telefon</span>
          <input value={form.phone} onChange={(e) => setField("phone", e.target.value)} placeholder="+994 50 000 00 00" />
        </label>
        <label className="field">
          <span>Valideyn</span>
          <input value={form.guardian} onChange={(e) => setField("guardian", e.target.value)} placeholder="Valideynin adı" />
        </label>
        <label className="field">
          <span>Davamiyyət (%)</span>
          <input type="number" min={0} max={100} value={form.attendance} onChange={(e) => setField("attendance", Number(e.target.value))} />
        </label>
        <label className="field">
          <span>Orta bal</span>
          <input type="number" min={0} max={5} step="0.1" value={form.average} onChange={(e) => setField("average", Number(e.target.value))} />
        </label>
        {error && <p className="form-error field-span-2">{error}</p>}
      </form>
    </Modal>
  );
}

export function TeacherModal({
  teacher,
  onClose,
  onSubmit,
}: {
  teacher?: Teacher;
  onClose: () => void;
  onSubmit: (teacher: Teacher) => void;
}) {
  const [form, setForm] = useState<Teacher>(() =>
    teacher ?? { id: newId("MT"), fullName: "", subject: SUBJECTS[0], email: "", department: "Dəqiq elmlər", experience: 1 },
  );
  const [error, setError] = useState("");
  function setField<K extends keyof Teacher>(key: K, value: Teacher[K]) {
    setForm((prev) => ({ ...prev, [key]: value }));
  }
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!form.fullName.trim()) {
      setError("Ad və soyadı doldurun.");
      return;
    }
    onSubmit({ ...form, fullName: form.fullName.trim() });
    onClose();
  }
  return (
    <Modal
      eyebrow={teacher ? "Müəllim kartı" : "Yeni qeyd"}
      title={teacher ? `${teacher.fullName} — redaktə` : "Yeni müəllim"}
      onClose={onClose}
      footer={<FormActions formId="teacher-form" onClose={onClose} />}
    >
      <form id="teacher-form" className="form-grid" onSubmit={submit}>
        <label className="field field-span-2">
          <span>Ad və soyad *</span>
          <input value={form.fullName} onChange={(e) => setField("fullName", e.target.value)} autoFocus placeholder="Rəna Əliyeva" />
        </label>
        <label className="field">
          <span>Fənn</span>
          <select value={form.subject} onChange={(e) => setField("subject", e.target.value)}>
            {SUBJECTS.map((s) => <option key={s}>{s}</option>)}
          </select>
        </label>
        <label className="field">
          <span>Şöbə</span>
          <select value={form.department} onChange={(e) => setField("department", e.target.value)}>
            {["Dəqiq elmlər", "Təbiət elmləri", "Humanitar", "Xarici dillər", "Texnologiya"].map((s) => <option key={s}>{s}</option>)}
          </select>
        </label>
        <label className="field field-span-2">
          <span>E-poçt</span>
          <input type="email" value={form.email} onChange={(e) => setField("email", e.target.value)} />
        </label>
        <label className="field">
          <span>Təcrübə (il)</span>
          <input type="number" min={0} max={60} value={form.experience} onChange={(e) => setField("experience", Number(e.target.value))} />
        </label>
        {error && <p className="form-error field-span-2">{error}</p>}
      </form>
    </Modal>
  );
}

export function ClassModal({
  classroom,
  onClose,
  onSubmit,
}: {
  classroom?: Classroom;
  onClose: () => void;
  onSubmit: (classroom: Classroom) => void;
}) {
  const [form, setForm] = useState<Classroom>(() =>
    classroom ?? { id: newId("CL"), name: "", homeroom: "", students: 20, capacity: 26, floor: 1 },
  );
  const [error, setError] = useState("");
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const name = form.name.trim().toUpperCase();
    if (!name) {
      setError("Sinif adını yazın.");
      return;
    }
    if (form.capacity < 1 || form.students > form.capacity) {
      setError("Şagird sayı tutumdan çox ola bilməz.");
      return;
    }
    onSubmit({ ...form, name });
    onClose();
  }
  return (
    <Modal
      eyebrow={classroom ? "Sinif kartı" : "Yeni qeyd"}
      title={classroom ? `${classroom.name} sinfi — redaktə` : "Yeni sinif"}
      onClose={onClose}
      footer={<FormActions formId="class-form" onClose={onClose} />}
    >
      <form id="class-form" className="form-grid" onSubmit={submit}>
        <label className="field">
          <span>Sinif adı *</span>
          <input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} autoFocus placeholder="7D" />
        </label>
        <label className="field">
          <span>Sinif müəllimi</span>
          <input value={form.homeroom} onChange={(e) => setForm({ ...form, homeroom: e.target.value })} placeholder="Rəna Əliyeva" />
        </label>
        <label className="field">
          <span>Şagird sayı</span>
          <input type="number" min={0} value={form.students} onChange={(e) => setForm({ ...form, students: Number(e.target.value) })} />
        </label>
        <label className="field">
          <span>Tutum</span>
          <input type="number" min={1} value={form.capacity} onChange={(e) => setForm({ ...form, capacity: Number(e.target.value) })} />
        </label>
        <label className="field">
          <span>Mərtəbə</span>
          <input type="number" min={1} max={5} value={form.floor} onChange={(e) => setForm({ ...form, floor: Number(e.target.value) })} />
        </label>
        {error && <p className="form-error field-span-2">{error}</p>}
      </form>
    </Modal>
  );
}

export function LessonModal({
  lesson,
  preset,
  classes,
  teachers,
  onClose,
  onSubmit,
  onDelete,
}: {
  lesson?: Lesson;
  preset?: { day?: number; period?: number; className?: string };
  classes: Classroom[];
  teachers: Teacher[];
  onClose: () => void;
  onSubmit: (lesson: Lesson) => boolean;
  onDelete?: (lesson: Lesson) => void;
}) {
  const [form, setForm] = useState<Lesson>(() =>
    lesson ?? {
      id: newId("LS"),
      day: preset?.day ?? 0,
      period: preset?.period ?? 1,
      className: preset?.className ?? classes[0]?.name ?? "7D",
      subject: SUBJECTS[0],
      teacher: teachers[0]?.fullName ?? "",
      room: "204",
    },
  );
  const [error, setError] = useState("");
  function setField<K extends keyof Lesson>(key: K, value: Lesson[K]) {
    setForm((prev) => ({ ...prev, [key]: value }));
  }
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!form.room.trim()) {
      setError("Otaq nömrəsini yazın.");
      return;
    }
    if (!onSubmit(form)) {
      setError("Bu sinifdə həmin gün və saatda artıq dərs var.");
      return;
    }
    onClose();
  }
  return (
    <Modal
      eyebrow={lesson ? "Dərs cədvəli" : "Cədvələ əlavə"}
      title={lesson ? `${form.subject} — redaktə` : "Yeni dərs"}
      onClose={onClose}
      width="md"
      footer={
        <FormActions
          formId="lesson-form"
          onClose={onClose}
          danger={lesson && onDelete ? (
            <button className="btn danger" type="button" onClick={() => onDelete(lesson)}>
              <Trash2 size={15} /> Sil
            </button>
          ) : undefined}
        />
      }
    >
      <form id="lesson-form" className="form-grid" onSubmit={submit}>
        <label className="field">
          <span>Sinif</span>
          <select value={form.className} onChange={(e) => setField("className", e.target.value)}>
            {classes.map((c) => <option key={c.id} value={c.name}>{c.name}</option>)}
            {!classes.some((c) => c.name === form.className) && <option value={form.className}>{form.className}</option>}
          </select>
        </label>
        <label className="field">
          <span>Gün</span>
          <select value={form.day} onChange={(e) => setField("day", Number(e.target.value))}>
            {WEEK_LONG.map((d, i) => <option key={d} value={i}>{d}</option>)}
          </select>
        </label>
        <label className="field">
          <span>Saat</span>
          <select value={form.period} onChange={(e) => setField("period", Number(e.target.value))}>
            {PERIODS.map((p) => <option key={p} value={p}>{p}-ci saat</option>)}
          </select>
        </label>
        <label className="field">
          <span>Fənn</span>
          <select value={form.subject} onChange={(e) => setField("subject", e.target.value)}>
            {SUBJECTS.map((s) => <option key={s}>{s}</option>)}
          </select>
        </label>
        <label className="field">
          <span>Müəllim</span>
          <select value={form.teacher} onChange={(e) => setField("teacher", e.target.value)}>
            {teachers.map((t) => <option key={t.id} value={t.fullName}>{t.fullName}</option>)}
          </select>
        </label>
        <label className="field">
          <span>Otaq</span>
          <input value={form.room} onChange={(e) => setField("room", e.target.value)} placeholder="204" />
        </label>
        {error && <p className="form-error field-span-2">{error}</p>}
      </form>
    </Modal>
  );
}

export function ConfirmDialog({
  title,
  message,
  confirmLabel = "Sil",
  onConfirm,
  onClose,
}: {
  title: string;
  message: string;
  confirmLabel?: string;
  onConfirm: () => void;
  onClose: () => void;
}) {
  return (
    <Modal
      eyebrow="Diqqət"
      title={title}
      onClose={onClose}
      width="sm"
      footer={
        <>
          <button className="btn ghost" type="button" onClick={onClose}>Ləğv et</button>
          <button className="btn danger" type="button" onClick={() => { onConfirm(); onClose(); }}><Trash2 size={15} /> {confirmLabel}</button>
        </>
      }
    >
      <p className="confirm-text">{message}</p>
    </Modal>
  );
}
