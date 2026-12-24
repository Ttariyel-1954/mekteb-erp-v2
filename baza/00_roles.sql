\set ON_ERROR_STOP on

-- Rollar: sahib (login yox), tətbiq (login var), oxuyan (login var).
SELECT 'CREATE ROLE mekteb_owner NOLOGIN'
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'mekteb_owner')\gexec

SELECT 'CREATE ROLE mekteb_app LOGIN'
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'mekteb_app')\gexec

SELECT 'CREATE ROLE mekteb_ro LOGIN'
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'mekteb_ro')\gexec

ALTER ROLE mekteb_owner NOLOGIN;
ALTER ROLE mekteb_app LOGIN PASSWORD 'MektebApp_2026!';
ALTER ROLE mekteb_ro  LOGIN PASSWORD 'MektebRo_2026!';

-- Yoxlama: üç rol görünməlidir.
SELECT rolname, rolcanlogin
FROM pg_roles
WHERE rolname IN ('mekteb_owner', 'mekteb_app', 'mekteb_ro')
ORDER BY rolname;
