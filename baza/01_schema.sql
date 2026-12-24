\set ON_ERROR_STOP on

-- Sxem sahibi: mekteb_owner
SET ROLE mekteb_owner;

CREATE SCHEMA IF NOT EXISTS mekteb AUTHORIZATION mekteb_owner;
ALTER SCHEMA mekteb OWNER TO mekteb_owner;

RESET ROLE;

-- Bazaya qoşulma icazəsi (bazanın adından asılı olmadan).
DO $$
BEGIN
  EXECUTE format(
    'GRANT CONNECT ON DATABASE %I TO mekteb_app, mekteb_ro',
    current_database()
  );
END
$$;

-- Sxemdən istifadə
GRANT USAGE ON SCHEMA mekteb TO mekteb_app, mekteb_ro;

-- Şifrə hash-ləri üçün (seed-də crypt/gen_salt istifadə olunacaq)
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Gələcəkdə yaradılacaq cədvəl və sequence-lər üçün standart icazələr
ALTER DEFAULT PRIVILEGES FOR ROLE mekteb_owner IN SCHEMA mekteb
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO mekteb_app;

ALTER DEFAULT PRIVILEGES FOR ROLE mekteb_owner IN SCHEMA mekteb
  GRANT USAGE, SELECT ON SEQUENCES TO mekteb_app;

ALTER DEFAULT PRIVILEGES FOR ROLE mekteb_owner IN SCHEMA mekteb
  GRANT SELECT ON TABLES TO mekteb_ro;

-- Yoxlama: sxem və icazələr
SELECT nspname AS sxem
FROM pg_namespace
WHERE nspname = 'mekteb';

SELECT
  has_schema_privilege('mekteb_app', 'mekteb', 'USAGE') AS app_usage,
  has_schema_privilege('mekteb_ro',  'mekteb', 'USAGE') AS ro_usage;
