\set ON_ERROR_STOP on

SET ROLE mekteb_owner;
SET search_path = mekteb, public;

-- 9. Rollar (admin, direktor, müəllim, ...)
CREATE TABLE roles (
  id          bigserial PRIMARY KEY,
  code        text NOT NULL UNIQUE,
  name        text NOT NULL,
  description text
);

-- 10. İcazələr (students.view, grades.edit, ...)
CREATE TABLE permissions (
  id          bigserial PRIMARY KEY,
  code        text NOT NULL UNIQUE,
  name        text NOT NULL,
  description text
);

-- 11. Rol–icazə əlaqəsi
CREATE TABLE role_permissions (
  role_id       bigint NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
  permission_id bigint NOT NULL REFERENCES permissions(id) ON DELETE CASCADE,
  PRIMARY KEY (role_id, permission_id)
);

-- 12. Sistem istifadəçiləri
CREATE TABLE users (
  id            bigserial PRIMARY KEY,
  username      text        NOT NULL UNIQUE,
  email         text        UNIQUE,
  password_hash text        NOT NULL,
  full_name     text        NOT NULL,
  role_id       bigint      NOT NULL REFERENCES roles(id),
  is_active     boolean     NOT NULL DEFAULT true,
  last_login_at timestamptz,
  created_at    timestamptz NOT NULL DEFAULT now(),
  updated_at    timestamptz NOT NULL DEFAULT now()
);

-- 13. Müəllimlər
CREATE TABLE teachers (
  id            bigserial PRIMARY KEY,
  first_name    text        NOT NULL,
  last_name     text        NOT NULL,
  father_name   text        NOT NULL,
  gender        text        NOT NULL,
  birth_date    date,
  phone         text,
  email         text        UNIQUE,
  hire_date     date,
  department_id bigint      REFERENCES departments(id) ON DELETE SET NULL,
  position      text,
  is_active     boolean     NOT NULL DEFAULT true,
  user_id       bigint      UNIQUE REFERENCES users(id) ON DELETE SET NULL,
  created_at    timestamptz NOT NULL DEFAULT now(),
  updated_at    timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT teachers_gender_chk CHECK (gender IN ('M','F'))
);

-- 14. Digər işçilər (katibə, mühasib, kitabxanaçı, ...)
CREATE TABLE staff (
  id            bigserial PRIMARY KEY,
  first_name    text        NOT NULL,
  last_name     text        NOT NULL,
  father_name   text        NOT NULL,
  gender        text        NOT NULL,
  birth_date    date,
  phone         text,
  email         text        UNIQUE,
  hire_date     date,
  department_id bigint      REFERENCES departments(id) ON DELETE SET NULL,
  position      text,
  is_active     boolean     NOT NULL DEFAULT true,
  user_id       bigint      UNIQUE REFERENCES users(id) ON DELETE SET NULL,
  created_at    timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT staff_gender_chk CHECK (gender IN ('M','F'))
);

-- Yoxlama: indi 14 cədvəl olmalıdır (8 + 6).
SELECT count(*) AS tables_after_access_people
FROM information_schema.tables
WHERE table_schema = 'mekteb' AND table_type = 'BASE TABLE';
