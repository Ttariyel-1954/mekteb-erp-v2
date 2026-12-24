\set ON_ERROR_STOP on

SET ROLE mekteb_owner;

-- Tətbiq rolu: oxumaq, yazmaq, silmək
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA mekteb TO mekteb_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA mekteb TO mekteb_app;

-- Oxuyan rol: yalnız oxumaq
GRANT SELECT ON ALL TABLES IN SCHEMA mekteb TO mekteb_ro;

-- Hər iki rol funksiyaları çağıra bilsin
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA mekteb TO mekteb_app, mekteb_ro;

-- Gələcək obyektlər üçün standart icazələr
ALTER DEFAULT PRIVILEGES FOR ROLE mekteb_owner IN SCHEMA mekteb
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO mekteb_app;
ALTER DEFAULT PRIVILEGES FOR ROLE mekteb_owner IN SCHEMA mekteb
  GRANT USAGE, SELECT ON SEQUENCES TO mekteb_app;
ALTER DEFAULT PRIVILEGES FOR ROLE mekteb_owner IN SCHEMA mekteb
  GRANT SELECT ON TABLES TO mekteb_ro;
ALTER DEFAULT PRIVILEGES FOR ROLE mekteb_owner IN SCHEMA mekteb
  GRANT EXECUTE ON FUNCTIONS TO mekteb_app, mekteb_ro;

RESET ROLE;

-- Yoxlama: icazələr
SELECT
  has_table_privilege('mekteb_app', 'mekteb.students', 'SELECT') AS app_select,
  has_table_privilege('mekteb_app', 'mekteb.students', 'INSERT') AS app_insert,
  has_table_privilege('mekteb_ro',  'mekteb.students', 'SELECT') AS ro_select,
  has_table_privilege('mekteb_ro',  'mekteb.students', 'INSERT') AS ro_insert,
  has_function_privilege('mekteb_app', 'mekteb.fn_current_academic_year()', 'EXECUTE') AS app_exec;
