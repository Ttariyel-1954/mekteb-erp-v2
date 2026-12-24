\set ON_ERROR_STOP on

SET ROLE mekteb_owner;
SET search_path = mekteb, public;

-- 53. Audit jurnalı
CREATE TABLE audit_log (
  id         bigserial PRIMARY KEY,
  user_id    bigint      REFERENCES users(id) ON DELETE SET NULL,
  action     text        NOT NULL,
  table_name text        NOT NULL,
  record_id  bigint,
  old_data   jsonb,
  new_data   jsonb,
  ip_address inet,
  created_at timestamptz NOT NULL DEFAULT now()
);

-- 54. Bildirişlər
CREATE TABLE notifications (
  id         bigserial PRIMARY KEY,
  user_id    bigint      NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  title      text        NOT NULL,
  message    text        NOT NULL,
  channel    text        NOT NULL DEFAULT 'app',
  is_read    boolean     NOT NULL DEFAULT false,
  created_at timestamptz NOT NULL DEFAULT now(),
  sent_at    timestamptz,
  CONSTRAINT notifications_channel_chk CHECK (channel IN ('app','email','sms','push'))
);

-- 55. Fayl əlavələri
CREATE TABLE attachments (
  id           bigserial PRIMARY KEY,
  table_name   text        NOT NULL,
  record_id    bigint      NOT NULL,
  file_name    text        NOT NULL,
  file_path    text        NOT NULL,
  mime_type    text,
  size_bytes   bigint,
  uploaded_by  bigint      REFERENCES users(id) ON DELETE SET NULL,
  created_at   timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT attachments_size_chk CHECK (size_bytes IS NULL OR size_bytes >= 0)
);

-- Yoxlama: 55 cədvəl olmalıdır.
SELECT count(*) AS total_tables
FROM information_schema.tables
WHERE table_schema = 'mekteb' AND table_type = 'BASE TABLE';

-- Cədvəl adları əlifba sırası ilə
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'mekteb' AND table_type = 'BASE TABLE'
ORDER BY table_name;
