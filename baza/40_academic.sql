\set ON_ERROR_STOP on

SET ROLE mekteb_owner;
SET search_path = mekteb, public;

-- 22. Davamiyyət
CREATE TABLE attendance (
  id              bigserial PRIMARY KEY,
  student_id      bigint      NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  class_id        bigint      NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
  attendance_date date        NOT NULL,
  period_no       integer     NOT NULL,
  status          text        NOT NULL,
  reason          text,
  recorded_by     bigint      REFERENCES users(id) ON DELETE SET NULL,
  created_at      timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT attendance_period_chk CHECK (period_no BETWEEN 1 AND 8),
  CONSTRAINT attendance_status_chk CHECK (status IN ('present','absent','late','excused','sick')),
  CONSTRAINT attendance_unique UNIQUE (student_id, attendance_date, period_no)
);

-- 23. Qiymətləndirmə başlıqları (test, layihə, şifahi, ...)
CREATE TABLE assessments (
  id               bigserial PRIMARY KEY,
  class_subject_id bigint      NOT NULL REFERENCES class_subjects(id) ON DELETE CASCADE,
  term_id          bigint      NOT NULL REFERENCES terms(id) ON DELETE CASCADE,
  name             text        NOT NULL,
  assessment_type  text        NOT NULL,
  max_score        numeric(6,2) NOT NULL DEFAULT 100,
  weight           numeric(5,2) NOT NULL DEFAULT 1,
  assessment_date  date,
  is_published     boolean     NOT NULL DEFAULT false,
  created_at       timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT assessments_type_chk CHECK (assessment_type IN ('quiz','test','homework','project','oral','exam')),
  CONSTRAINT assessments_max_chk CHECK (max_score > 0),
  CONSTRAINT assessments_weight_chk CHECK (weight > 0)
);

-- 24. Qiymətlər
CREATE TABLE grades (
  id               bigserial PRIMARY KEY,
  student_id       bigint      NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  class_subject_id bigint      NOT NULL REFERENCES class_subjects(id) ON DELETE CASCADE,
  term_id          bigint      NOT NULL REFERENCES terms(id) ON DELETE CASCADE,
  assessment_id    bigint      REFERENCES assessments(id) ON DELETE SET NULL,
  assessment_type  text        NOT NULL,
  score            numeric(6,2),
  max_score        numeric(6,2) NOT NULL DEFAULT 100,
  grade_date       date        NOT NULL,
  comment          text,
  recorded_by      bigint      REFERENCES users(id) ON DELETE SET NULL,
  created_at       timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT grades_type_chk CHECK (assessment_type IN ('quiz','test','homework','project','oral','exam')),
  CONSTRAINT grades_score_chk CHECK (score IS NULL OR score >= 0),
  CONSTRAINT grades_max_chk CHECK (max_score > 0),
  CONSTRAINT grades_unique UNIQUE (student_id, class_subject_id, term_id, assessment_type, grade_date)
);

-- 25. İmtahan cədvəli
CREATE TABLE exam_schedules (
  id               bigserial PRIMARY KEY,
  academic_year_id bigint      NOT NULL REFERENCES academic_years(id) ON DELETE CASCADE,
  term_id          bigint      NOT NULL REFERENCES terms(id) ON DELETE CASCADE,
  class_id         bigint      NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
  subject_id       bigint      NOT NULL REFERENCES subjects(id),
  exam_date        date        NOT NULL,
  start_time       time        NOT NULL,
  end_time         time        NOT NULL,
  room_id          bigint      REFERENCES rooms(id) ON DELETE SET NULL,
  max_score        numeric(6,2) NOT NULL DEFAULT 100,
  is_published     boolean     NOT NULL DEFAULT false,
  created_at       timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT exam_schedules_time_chk CHECK (end_time > start_time),
  CONSTRAINT exam_schedules_max_chk CHECK (max_score > 0)
);

-- 26. İmtahan nəticələri
CREATE TABLE exam_results (
  id               bigserial PRIMARY KEY,
  exam_schedule_id bigint      NOT NULL REFERENCES exam_schedules(id) ON DELETE CASCADE,
  student_id       bigint      NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  score            numeric(6,2),
  is_present       boolean     NOT NULL DEFAULT true,
  comment          text,
  created_at       timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT exam_results_score_chk CHECK (score IS NULL OR score >= 0),
  CONSTRAINT exam_results_unique UNIQUE (exam_schedule_id, student_id)
);

-- 27. Ev tapşırıqları
CREATE TABLE homework (
  id               bigserial PRIMARY KEY,
  class_subject_id bigint      NOT NULL REFERENCES class_subjects(id) ON DELETE CASCADE,
  title            text        NOT NULL,
  description      text,
  due_date         date        NOT NULL,
  max_score        numeric(6,2) NOT NULL DEFAULT 100,
  created_by       bigint      REFERENCES users(id) ON DELETE SET NULL,
  created_at       timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT homework_max_chk CHECK (max_score > 0)
);

-- 28. Ev tapşırığı təqdimatları
CREATE TABLE homework_submissions (
  id               bigserial PRIMARY KEY,
  homework_id      bigint      NOT NULL REFERENCES homework(id) ON DELETE CASCADE,
  student_id       bigint      NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  submitted_at     timestamptz,
  content          text,
  attachment_path  text,
  score            numeric(6,2),
  teacher_comment  text,
  status           text        NOT NULL DEFAULT 'submitted',
  created_at       timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT homework_submissions_score_chk CHECK (score IS NULL OR score >= 0),
  CONSTRAINT homework_submissions_status_chk CHECK (status IN ('submitted','graded','late','missing')),
  CONSTRAINT homework_submissions_unique UNIQUE (homework_id, student_id)
);

-- 29. Dərs planları
CREATE TABLE lesson_plans (
  id               bigserial PRIMARY KEY,
  class_subject_id bigint      NOT NULL REFERENCES class_subjects(id) ON DELETE CASCADE,
  term_id          bigint      NOT NULL REFERENCES terms(id) ON DELETE CASCADE,
  week_no          integer     NOT NULL,
  topic            text        NOT NULL,
  objectives       text,
  resources        text,
  created_by       bigint      REFERENCES users(id) ON DELETE SET NULL,
  created_at       timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT lesson_plans_week_chk CHECK (week_no BETWEEN 1 AND 40),
  CONSTRAINT lesson_plans_unique UNIQUE (class_subject_id, term_id, week_no)
);

-- 30. Şagird haqqında qeydlər
CREATE TABLE student_notes (
  id          bigserial PRIMARY KEY,
  student_id  bigint      NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  teacher_id  bigint      REFERENCES teachers(id) ON DELETE SET NULL,
  note_date   date        NOT NULL DEFAULT CURRENT_DATE,
  category    text        NOT NULL,
  note        text        NOT NULL,
  is_private  boolean     NOT NULL DEFAULT false,
  created_at  timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT student_notes_category_chk CHECK (category IN ('academic','behavior','health','other'))
);

-- 31. Davranış hadisələri
CREATE TABLE behavior_incidents (
  id            bigserial PRIMARY KEY,
  student_id    bigint      NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  incident_date date        NOT NULL,
  incident_type text        NOT NULL,
  description   text,
  severity      text        NOT NULL DEFAULT 'low',
  action_taken  text,
  reported_by   bigint      REFERENCES teachers(id) ON DELETE SET NULL,
  created_at    timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT behavior_severity_chk CHECK (severity IN ('low','medium','high'))
);

-- 32. Valideyn görüşləri
CREATE TABLE parent_meetings (
  id             bigserial PRIMARY KEY,
  student_id     bigint      NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  guardian_id    bigint      REFERENCES guardians(id) ON DELETE SET NULL,
  teacher_id     bigint      REFERENCES teachers(id) ON DELETE SET NULL,
  meeting_date   timestamptz NOT NULL,
  topic          text,
  notes          text,
  next_meeting_at timestamptz,
  created_at     timestamptz NOT NULL DEFAULT now()
);

-- 33. Şagird sənədləri
CREATE TABLE student_documents (
  id              bigserial PRIMARY KEY,
  student_id      bigint      NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  document_type   text        NOT NULL,
  document_number text,
  issue_date      date,
  expiry_date     date,
  file_path       text,
  created_at      timestamptz NOT NULL DEFAULT now()
);

-- 34. Sağlamlıq kartı
CREATE TABLE health_records (
  id                  bigserial PRIMARY KEY,
  student_id          bigint      NOT NULL UNIQUE REFERENCES students(id) ON DELETE CASCADE,
  blood_type          text,
  allergies           text,
  chronic_conditions  text,
  emergency_contact   text,
  notes               text,
  updated_at          timestamptz NOT NULL DEFAULT now()
);

-- 35. Sinifdən sinifə keçid / transfer
CREATE TABLE student_transfers (
  id             bigserial PRIMARY KEY,
  student_id     bigint      NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  from_class_id  bigint      REFERENCES classes(id) ON DELETE SET NULL,
  to_class_id    bigint      REFERENCES classes(id) ON DELETE SET NULL,
  transfer_date  date        NOT NULL,
  reason         text,
  approved_by    bigint      REFERENCES staff(id) ON DELETE SET NULL,
  created_at     timestamptz NOT NULL DEFAULT now()
);

-- Yoxlama: indi 35 cədvəl olmalıdır.
SELECT count(*) AS tables_after_academic
FROM information_schema.tables
WHERE table_schema = 'mekteb' AND table_type = 'BASE TABLE';
