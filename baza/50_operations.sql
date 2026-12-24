\set ON_ERROR_STOP on

SET ROLE mekteb_owner;
SET search_path = mekteb, public;

-- 36. Ödəniş növləri
CREATE TABLE fee_types (
  id         bigserial PRIMARY KEY,
  name       text        NOT NULL UNIQUE,
  code       text        NOT NULL UNIQUE,
  amount     numeric(12,2) NOT NULL,
  currency   text        NOT NULL DEFAULT 'AZN',
  is_active  boolean     NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT fee_types_amount_chk CHECK (amount >= 0)
);

-- 37. Şagirdin ödənişi
CREATE TABLE student_fees (
  id               bigserial PRIMARY KEY,
  student_id       bigint        NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  fee_type_id      bigint        NOT NULL REFERENCES fee_types(id),
  academic_year_id bigint        NOT NULL REFERENCES academic_years(id) ON DELETE CASCADE,
  amount_due       numeric(12,2) NOT NULL,
  discount         numeric(12,2) NOT NULL DEFAULT 0,
  amount_paid      numeric(12,2) NOT NULL DEFAULT 0,
  due_date         date,
  status           text          NOT NULL DEFAULT 'pending',
  created_at       timestamptz   NOT NULL DEFAULT now(),
  updated_at       timestamptz   NOT NULL DEFAULT now(),
  CONSTRAINT student_fees_due_chk CHECK (amount_due >= 0),
  CONSTRAINT student_fees_discount_chk CHECK (discount >= 0),
  CONSTRAINT student_fees_paid_chk CHECK (amount_paid >= 0),
  CONSTRAINT student_fees_status_chk CHECK (status IN ('pending','partial','paid','overdue','cancelled')),
  CONSTRAINT student_fees_unique UNIQUE (student_id, fee_type_id, academic_year_id)
);

-- 38. Ödənişlər
CREATE TABLE payments (
  id              bigserial PRIMARY KEY,
  student_fee_id  bigint        NOT NULL REFERENCES student_fees(id) ON DELETE CASCADE,
  amount          numeric(12,2) NOT NULL,
  payment_date    date          NOT NULL DEFAULT CURRENT_DATE,
  method          text          NOT NULL DEFAULT 'cash',
  receipt_no      text          UNIQUE,
  note            text,
  created_by      bigint        REFERENCES users(id) ON DELETE SET NULL,
  created_at      timestamptz   NOT NULL DEFAULT now(),
  CONSTRAINT payments_amount_chk CHECK (amount > 0),
  CONSTRAINT payments_method_chk CHECK (method IN ('cash','card','bank_transfer','online','other'))
);

-- 39. Xərclər
CREATE TABLE expenses (
  id           bigserial PRIMARY KEY,
  category     text        NOT NULL,
  description  text,
  amount       numeric(12,2) NOT NULL,
  expense_date date        NOT NULL,
  vendor       text,
  invoice_no   text,
  created_by   bigint      REFERENCES users(id) ON DELETE SET NULL,
  created_at   timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT expenses_amount_chk CHECK (amount > 0)
);

-- 40. Kitablar
CREATE TABLE books (
  id              bigserial PRIMARY KEY,
  title           text        NOT NULL,
  author          text,
  isbn            text        UNIQUE,
  publisher       text,
  publication_year integer,
  category        text,
  total_copies    integer     NOT NULL DEFAULT 1,
  available_copies integer    NOT NULL DEFAULT 1,
  shelf_location  text,
  is_active       boolean     NOT NULL DEFAULT true,
  created_at      timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT books_total_chk CHECK (total_copies > 0),
  CONSTRAINT books_available_chk CHECK (available_copies >= 0 AND available_copies <= total_copies)
);

-- 41. Kitab ixracı
CREATE TABLE book_loans (
  id              bigserial PRIMARY KEY,
  book_id         bigint      NOT NULL REFERENCES books(id) ON DELETE CASCADE,
  student_id      bigint      REFERENCES students(id) ON DELETE SET NULL,
  teacher_id      bigint      REFERENCES teachers(id) ON DELETE SET NULL,
  checked_out_at  timestamptz NOT NULL DEFAULT now(),
  due_date        date        NOT NULL,
  returned_at     timestamptz,
  status          text        NOT NULL DEFAULT 'active',
  notes           text,
  created_at      timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT book_loans_status_chk CHECK (status IN ('active','returned','overdue','lost')),
  CONSTRAINT book_loans_borrower_chk CHECK (student_id IS NOT NULL OR teacher_id IS NOT NULL)
);

-- 42. Nəqliyyat vasitələri
CREATE TABLE vehicles (
  id           bigserial PRIMARY KEY,
  plate_number text        NOT NULL UNIQUE,
  model        text,
  capacity     integer     NOT NULL,
  driver_name  text,
  driver_phone text,
  is_active    boolean     NOT NULL DEFAULT true,
  created_at   timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT vehicles_capacity_chk CHECK (capacity > 0)
);

-- 43. Marşrutlar
CREATE TABLE routes (
  id          bigserial PRIMARY KEY,
  name        text        NOT NULL UNIQUE,
  description text,
  vehicle_id  bigint      REFERENCES vehicles(id) ON DELETE SET NULL,
  start_point text,
  end_point   text,
  is_active   boolean     NOT NULL DEFAULT true,
  created_at  timestamptz NOT NULL DEFAULT now()
);

-- 44. Dayanacaqlar
CREATE TABLE route_stops (
  id           bigserial PRIMARY KEY,
  route_id     bigint      NOT NULL REFERENCES routes(id) ON DELETE CASCADE,
  stop_name    text        NOT NULL,
  stop_order   integer     NOT NULL,
  pickup_time  time,
  dropoff_time time,
  CONSTRAINT route_stops_order_chk CHECK (stop_order > 0),
  CONSTRAINT route_stops_unique UNIQUE (route_id, stop_order)
);

-- 45. Şagirdin nəqliyyatı
CREATE TABLE student_transport (
  id          bigserial PRIMARY KEY,
  student_id  bigint      NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  route_id    bigint      NOT NULL REFERENCES routes(id),
  stop_id     bigint      REFERENCES route_stops(id) ON DELETE SET NULL,
  direction   text        NOT NULL,
  start_date  date,
  end_date    date,
  is_active   boolean     NOT NULL DEFAULT true,
  CONSTRAINT student_transport_direction_chk CHECK (direction IN ('to_school','from_school','both')),
  CONSTRAINT student_transport_unique UNIQUE (student_id, route_id, direction)
);

-- 46. Yemək planları
CREATE TABLE meal_plans (
  id           bigserial PRIMARY KEY,
  name         text        NOT NULL UNIQUE,
  price_per_day numeric(8,2) NOT NULL,
  description  text,
  is_active    boolean     NOT NULL DEFAULT true,
  created_at   timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT meal_plans_price_chk CHECK (price_per_day >= 0)
);

-- 47. Şagirdin yeməyi
CREATE TABLE student_meals (
  id               bigserial PRIMARY KEY,
  student_id       bigint      NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  meal_plan_id     bigint      NOT NULL REFERENCES meal_plans(id),
  academic_year_id bigint      NOT NULL REFERENCES academic_years(id) ON DELETE CASCADE,
  start_date       date        NOT NULL,
  end_date         date,
  is_active        boolean     NOT NULL DEFAULT true,
  CONSTRAINT student_meals_unique UNIQUE (student_id, meal_plan_id, academic_year_id)
);

-- 48. Elanlar
CREATE TABLE announcements (
  id           bigserial PRIMARY KEY,
  title        text        NOT NULL,
  body         text        NOT NULL,
  audience     text        NOT NULL DEFAULT 'all',
  publish_at   timestamptz NOT NULL DEFAULT now(),
  expires_at   timestamptz,
  is_published boolean     NOT NULL DEFAULT false,
  created_by   bigint      REFERENCES users(id) ON DELETE SET NULL,
  created_at   timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT announcements_audience_chk CHECK (audience IN ('all','students','parents','teachers','staff'))
);

-- 49. Tədbirlər
CREATE TABLE events (
  id          bigserial PRIMARY KEY,
  title       text        NOT NULL,
  description text,
  event_start timestamptz NOT NULL,
  event_end   timestamptz,
  location    text,
  audience    text        NOT NULL DEFAULT 'all',
  created_by  bigint      REFERENCES users(id) ON DELETE SET NULL,
  created_at  timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT events_audience_chk CHECK (audience IN ('all','students','parents','teachers','staff'))
);

-- 50. Tədbir iştirakçıları
CREATE TABLE event_participants (
  id         bigserial PRIMARY KEY,
  event_id   bigint      NOT NULL REFERENCES events(id) ON DELETE CASCADE,
  student_id bigint      REFERENCES students(id) ON DELETE CASCADE,
  teacher_id bigint      REFERENCES teachers(id) ON DELETE SET NULL,
  status     text        NOT NULL DEFAULT 'registered',
  created_at timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT event_participants_status_chk CHECK (status IN ('registered','attended','cancelled')),
  CONSTRAINT event_participants_one_chk CHECK (student_id IS NOT NULL OR teacher_id IS NOT NULL)
);

-- 51. Klublar
CREATE TABLE clubs (
  id           bigserial PRIMARY KEY,
  name         text        NOT NULL UNIQUE,
  description  text,
  teacher_id   bigint      REFERENCES teachers(id) ON DELETE SET NULL,
  meeting_day  integer,
  meeting_time time,
  capacity     integer,
  is_active    boolean     NOT NULL DEFAULT true,
  created_at   timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT clubs_day_chk CHECK (meeting_day IS NULL OR meeting_day BETWEEN 1 AND 5),
  CONSTRAINT clubs_capacity_chk CHECK (capacity IS NULL OR capacity > 0)
);

-- 52. Klub üzvləri
CREATE TABLE club_members (
  id         bigserial PRIMARY KEY,
  club_id    bigint      NOT NULL REFERENCES clubs(id) ON DELETE CASCADE,
  student_id bigint      NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  joined_at  date        NOT NULL DEFAULT CURRENT_DATE,
  is_active  boolean     NOT NULL DEFAULT true,
  CONSTRAINT club_members_unique UNIQUE (club_id, student_id)
);

-- Yoxlama: indi 52 cədvəl olmalıdır.
SELECT count(*) AS tables_after_operations
FROM information_schema.tables
WHERE table_schema = 'mekteb' AND table_type = 'BASE TABLE';
