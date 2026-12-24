\set ON_ERROR_STOP on

SET ROLE mekteb_owner;
SET search_path = mekteb, public;

-- 15. Siniflər
CREATE TABLE classes (
  id                  bigserial PRIMARY KEY,
  academic_year_id    bigint      NOT NULL REFERENCES academic_years(id) ON DELETE CASCADE,
  grade_level_id      bigint      NOT NULL REFERENCES grade_levels(id),
  name                text        NOT NULL,
  code                text        NOT NULL,
  capacity            integer     NOT NULL DEFAULT 30,
  homeroom_teacher_id bigint      REFERENCES teachers(id) ON DELETE SET NULL,
  room_id             bigint      REFERENCES rooms(id) ON DELETE SET NULL,
  is_active           boolean     NOT NULL DEFAULT true,
  created_at          timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT classes_capacity_chk CHECK (capacity BETWEEN 1 AND 50),
  CONSTRAINT classes_unique_name UNIQUE (academic_year_id, name),
  CONSTRAINT classes_unique_code UNIQUE (academic_year_id, code)
);

-- 16. Şagirdlər
CREATE TABLE students (
  id            bigserial PRIMARY KEY,
  first_name    text        NOT NULL,
  last_name     text        NOT NULL,
  father_name   text        NOT NULL,
  gender        text        NOT NULL,
  birth_date    date,
  national_id   text        UNIQUE,
  class_id      bigint      REFERENCES classes(id) ON DELETE SET NULL,
  admission_date date,
  status        text        NOT NULL DEFAULT 'active',
  address       text,
  phone         text,
  email         text,
  photo_url     text,
  created_at    timestamptz NOT NULL DEFAULT now(),
  updated_at    timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT students_gender_chk CHECK (gender IN ('M','F')),
  CONSTRAINT students_status_chk CHECK (status IN ('active','graduated','transferred','expelled','inactive'))
);

-- 17. Valideynlər / qəyyumlar
CREATE TABLE guardians (
  id            bigserial PRIMARY KEY,
  first_name    text        NOT NULL,
  last_name     text        NOT NULL,
  father_name   text        NOT NULL,
  gender        text        NOT NULL,
  phone         text        NOT NULL,
  email         text,
  occupation    text,
  workplace     text,
  address       text,
  is_active     boolean     NOT NULL DEFAULT true,
  created_at    timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT guardians_gender_chk CHECK (gender IN ('M','F'))
);

-- 18. Şagird–valideyn əlaqəsi
CREATE TABLE student_guardians (
  id            bigserial PRIMARY KEY,
  student_id    bigint      NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  guardian_id   bigint      NOT NULL REFERENCES guardians(id) ON DELETE CASCADE,
  relation      text        NOT NULL,
  is_primary    boolean     NOT NULL DEFAULT false,
  can_pickup    boolean     NOT NULL DEFAULT true,
  created_at    timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT student_guardians_relation_chk CHECK (relation IN ('mother','father','grandparent','guardian','other')),
  CONSTRAINT student_guardians_unique UNIQUE (student_id, guardian_id)
);

-- 19. Sinif–fənn–müəllim təyinatı
CREATE TABLE class_subjects (
  id           bigserial PRIMARY KEY,
  class_id     bigint      NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
  subject_id   bigint      NOT NULL REFERENCES subjects(id),
  teacher_id   bigint      NOT NULL REFERENCES teachers(id),
  weekly_hours integer     NOT NULL,
  is_active    boolean     NOT NULL DEFAULT true,
  created_at   timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT class_subjects_hours_chk CHECK (weekly_hours BETWEEN 1 AND 10),
  CONSTRAINT class_subjects_unique UNIQUE (class_id, subject_id)
);

-- 20. Həftəlik dərs cədvəli
CREATE TABLE timetable_entries (
  id               bigserial PRIMARY KEY,
  academic_year_id bigint      NOT NULL REFERENCES academic_years(id) ON DELETE CASCADE,
  class_id         bigint      NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
  class_subject_id bigint      NOT NULL REFERENCES class_subjects(id) ON DELETE CASCADE,
  teacher_id       bigint      NOT NULL REFERENCES teachers(id),
  room_id          bigint      REFERENCES rooms(id) ON DELETE SET NULL,
  day_of_week      integer     NOT NULL,
  period_no        integer     NOT NULL,
  week_type        text        NOT NULL DEFAULT 'normal',
  created_at       timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT timetable_day_chk CHECK (day_of_week BETWEEN 1 AND 5),
  CONSTRAINT timetable_period_chk CHECK (period_no BETWEEN 1 AND 8),
  CONSTRAINT timetable_week_type_chk CHECK (week_type IN ('normal','alternate'))
);

-- 21. Şagirdin tədris ilinə yazılması
CREATE TABLE enrollments (
  id               bigserial PRIMARY KEY,
  student_id       bigint      NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  academic_year_id bigint      NOT NULL REFERENCES academic_years(id) ON DELETE CASCADE,
  class_id         bigint      NOT NULL REFERENCES classes(id),
  start_date       date        NOT NULL,
  end_date         date,
  status           text        NOT NULL DEFAULT 'active',
  created_at       timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT enrollments_status_chk CHECK (status IN ('active','completed','transferred','withdrawn')),
  CONSTRAINT enrollments_unique UNIQUE (student_id, academic_year_id)
);

-- Yoxlama: indi 21 cədvəl olmalıdır.
SELECT count(*) AS tables_after_school
FROM information_schema.tables
WHERE table_schema = 'mekteb' AND table_type = 'BASE TABLE';
