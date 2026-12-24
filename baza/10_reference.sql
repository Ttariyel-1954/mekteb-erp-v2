\set ON_ERROR_STOP on

SET ROLE mekteb_owner;
SET search_path = mekteb, public;

-- 1. Tədris illəri
CREATE TABLE academic_years (
  id          bigserial PRIMARY KEY,
  name        text        NOT NULL UNIQUE,
  start_date  date        NOT NULL,
  end_date    date        NOT NULL,
  is_active   boolean     NOT NULL DEFAULT false,
  created_at  timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT academic_years_date_chk CHECK (end_date > start_date)
);

-- 2. Tədris illərinin yarımilləri
CREATE TABLE terms (
  id               bigserial PRIMARY KEY,
  academic_year_id bigint      NOT NULL REFERENCES academic_years(id) ON DELETE CASCADE,
  name             text        NOT NULL,
  start_date       date        NOT NULL,
  end_date         date        NOT NULL,
  is_active        boolean     NOT NULL DEFAULT false,
  created_at       timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT terms_date_chk CHECK (end_date > start_date),
  CONSTRAINT terms_unique UNIQUE (academic_year_id, name)
);

-- 3. Sinif səviyyələri (5, 6, 7, ... 11)
CREATE TABLE grade_levels (
  id       bigserial PRIMARY KEY,
  level_no integer   NOT NULL UNIQUE,
  name     text      NOT NULL,
  CONSTRAINT grade_levels_level_chk CHECK (level_no BETWEEN 1 AND 12)
);

-- 4. Dərs saatları (1-ci saat, 2-ci saat, ...)
CREATE TABLE lesson_periods (
  id         bigserial PRIMARY KEY,
  period_no  integer NOT NULL UNIQUE,
  start_time time    NOT NULL,
  end_time   time    NOT NULL,
  is_break   boolean NOT NULL DEFAULT false,
  CONSTRAINT lesson_periods_time_chk CHECK (end_time > start_time),
  CONSTRAINT lesson_periods_no_chk CHECK (period_no BETWEEN 1 AND 12)
);

-- 5. Otaqlar
CREATE TABLE rooms (
  id        bigserial PRIMARY KEY,
  name      text      NOT NULL UNIQUE,
  building  text,
  floor     integer,
  capacity  integer   NOT NULL DEFAULT 30,
  room_type text      NOT NULL DEFAULT 'classroom',
  is_active boolean   NOT NULL DEFAULT true,
  CONSTRAINT rooms_capacity_chk CHECK (capacity > 0),
  CONSTRAINT rooms_type_chk CHECK (room_type IN ('classroom','lab','gym','library','office','other'))
);

-- 6. Fənlər şöbələri
CREATE TABLE departments (
  id          bigserial PRIMARY KEY,
  name        text        NOT NULL UNIQUE,
  description text,
  created_at  timestamptz NOT NULL DEFAULT now()
);

-- 7. Fənlər
CREATE TABLE subjects (
  id                 bigserial PRIMARY KEY,
  name               text      NOT NULL UNIQUE,
  code               text      NOT NULL UNIQUE,
  department_id      bigint    REFERENCES departments(id) ON DELETE SET NULL,
  weekly_hours_default integer NOT NULL DEFAULT 2,
  is_elective        boolean   NOT NULL DEFAULT false,
  is_active          boolean   NOT NULL DEFAULT true,
  created_at         timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT subjects_hours_chk CHECK (weekly_hours_default BETWEEN 1 AND 10)
);

-- 8. Tətil və bayram günləri
CREATE TABLE holidays (
  id           bigserial PRIMARY KEY,
  holiday_date date    NOT NULL UNIQUE,
  name         text    NOT NULL,
  is_school_day boolean NOT NULL DEFAULT false
);

-- Yoxlama: bu mərhələdə 8 cədvəl olmalıdır.
SELECT count(*) AS reference_tables
FROM information_schema.tables
WHERE table_schema = 'mekteb' AND table_type = 'BASE TABLE';
