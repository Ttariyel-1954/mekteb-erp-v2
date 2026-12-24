\set ON_ERROR_STOP on

SET ROLE mekteb_owner;
SET search_path = mekteb, public;

-- Rollar
INSERT INTO roles (code, name, description) VALUES
  ('admin',      'Administrator', 'Sistemin tam idarəsi'),
  ('director',   'Direktor',      'Məktəbin rəhbərliyi'),
  ('teacher',    'Müəllim',       'Dərslər və qiymətlər'),
  ('accountant', 'Mühasib',       'Maliyyə və ödənişlər'),
  ('librarian',  'Kitabxanaçı',   'Kitabxana'),
  ('parent',     'Valideyn',      'Valideyn paneli'),
  ('student',    'Şagird',        'Şagird paneli'),
  ('staff',      'İşçi',          'Digər işçilər')
ON CONFLICT (code) DO NOTHING;

-- İcazələr
INSERT INTO permissions (code, name, description) VALUES
  ('students.view',     'Şagirdlərə baxış',        'Şagird siyahısını görmək'),
  ('students.edit',     'Şagirdləri redaktə',      'Şagird əlavə/redaktə/silmək'),
  ('grades.view',       'Qiymətlərə baxış',        'Qiymətləri görmək'),
  ('grades.edit',       'Qiymətləri redaktə',      'Qiymət vermək'),
  ('attendance.view',   'Davamiyyətə baxış',       'Davamiyyəti görmək'),
  ('attendance.edit',   'Davamiyyəti redaktə',     'Davamiyyət qeyd etmək'),
  ('finance.view',      'Maliyyəyə baxış',         'Ödənişləri görmək'),
  ('finance.edit',      'Maliyyəni redaktə',       'Ödəniş və xərc yazmaq'),
  ('library.view',      'Kitabxanaya baxış',       'Kitabları görmək'),
  ('library.edit',      'Kitabxananı redaktə',     'Kitab verib-qaytarmaq'),
  ('reports.view',      'Hesabatlara baxış',       'Hesabatları görmək'),
  ('timetable.view',    'Cədvələ baxış',           'Dərs cədvəlini görmək'),
  ('timetable.edit',    'Cədvəli redaktə',         'Dərs cədvəlini dəyişmək'),
  ('users.manage',      'İstifadəçiləri idarə et', 'İstifadəçi yaratmaq'),
  ('settings.manage',   'Sazlamaları idarə et',    'Sistem sazlamaları')
ON CONFLICT (code) DO NOTHING;

-- Rol–icazə əlaqələri
INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id
FROM roles r CROSS JOIN permissions p
WHERE r.code = 'admin'
ON CONFLICT DO NOTHING;

INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id
FROM roles r CROSS JOIN permissions p
WHERE r.code = 'director'
  AND p.code NOT IN ('users.manage', 'settings.manage')
ON CONFLICT DO NOTHING;

INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id
FROM roles r JOIN permissions p ON p.code IN (
  'students.view', 'grades.view', 'grades.edit',
  'attendance.view', 'attendance.edit', 'timetable.view', 'reports.view'
)
WHERE r.code = 'teacher'
ON CONFLICT DO NOTHING;

INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id
FROM roles r JOIN permissions p ON p.code IN (
  'grades.view', 'attendance.view', 'timetable.view'
)
WHERE r.code = 'student'
ON CONFLICT DO NOTHING;

INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id
FROM roles r JOIN permissions p ON p.code IN (
  'grades.view', 'attendance.view', 'timetable.view', 'reports.view'
)
WHERE r.code = 'parent'
ON CONFLICT DO NOTHING;

INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id
FROM roles r JOIN permissions p ON p.code IN (
  'finance.view', 'finance.edit', 'students.view', 'reports.view'
)
WHERE r.code = 'accountant'
ON CONFLICT DO NOTHING;

INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id
FROM roles r JOIN permissions p ON p.code IN (
  'library.view', 'library.edit', 'students.view'
)
WHERE r.code = 'librarian'
ON CONFLICT DO NOTHING;

INSERT INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id
FROM roles r JOIN permissions p ON p.code IN (
  'students.view', 'timetable.view'
)
WHERE r.code = 'staff'
ON CONFLICT DO NOTHING;

-- Sistem istifadəçiləri
INSERT INTO users (username, email, password_hash, full_name, role_id)
SELECT
  'admin',
  'admin@mekteb.local',
  crypt('DemoPass123!', gen_salt('bf')),
  'Sistem Administratoru',
  (SELECT id FROM roles WHERE code = 'admin')
WHERE NOT EXISTS (SELECT 1 FROM users WHERE username = 'admin');

INSERT INTO users (username, email, password_hash, full_name, role_id)
SELECT
  'direktor',
  'direktor@mekteb.local',
  crypt('DemoPass123!', gen_salt('bf')),
  'Məktəb Direktoru',
  (SELECT id FROM roles WHERE code = 'director')
WHERE NOT EXISTS (SELECT 1 FROM users WHERE username = 'direktor');

INSERT INTO users (username, email, password_hash, full_name, role_id)
SELECT
  'muellim' || lpad(g::text, 2, '0'),
  'muellim' || lpad(g::text, 2, '0') || '@mekteb.local',
  crypt('DemoPass123!', gen_salt('bf')),
  'Müəllim ' || lpad(g::text, 2, '0'),
  (SELECT id FROM roles WHERE code = 'teacher')
FROM generate_series(1, 64) AS g
WHERE NOT EXISTS (
  SELECT 1 FROM users u WHERE u.username = 'muellim' || lpad(g::text, 2, '0')
);

INSERT INTO users (username, email, password_hash, full_name, role_id)
SELECT
  'staff' || lpad(g::text, 2, '0'),
  'staff' || lpad(g::text, 2, '0') || '@mekteb.local',
  crypt('DemoPass123!', gen_salt('bf')),
  'İşçi ' || lpad(g::text, 2, '0'),
  CASE g
    WHEN 1 THEN (SELECT id FROM roles WHERE code = 'accountant')
    WHEN 2 THEN (SELECT id FROM roles WHERE code = 'staff')
    WHEN 3 THEN (SELECT id FROM roles WHERE code = 'librarian')
    ELSE (SELECT id FROM roles WHERE code = 'staff')
  END
FROM generate_series(1, 4) AS g
WHERE NOT EXISTS (
  SELECT 1 FROM users u WHERE u.username = 'staff' || lpad(g::text, 2, '0')
);

-- Şöbələr
INSERT INTO departments (name, description) VALUES
  ('Riyaziyyat və informatika', 'Riyaziyyat, informatika'),
  ('Fizika və astronomiya', 'Fizika, astronomiya'),
  ('Kimya və biologiya', 'Kimya, biologiya, ekologiya'),
  ('Humanitar fənlər', 'Dil, ədəbiyyat, tarix'),
  ('Xarici dillər', 'İngilis, rus, ikinci xarici dil'),
  ('Təbiət elmləri', 'Coğrafiya və təbiət'),
  ('İncəsənət və idman', 'Musiqi, incəsənət, idman'),
  ('Texnologiya və layihələr', 'Texnologiya, layihə təlimi')
ON CONFLICT (name) DO NOTHING;

-- Fənlər (20)
INSERT INTO subjects (name, code, department_id, weekly_hours_default) VALUES
  ('Azərbaycan dili', 'AZ', (SELECT id FROM departments WHERE name='Humanitar fənlər'), 2),
  ('Ədəbiyyat', 'ED', (SELECT id FROM departments WHERE name='Humanitar fənlər'), 2),
  ('Riyaziyyat', 'RI', (SELECT id FROM departments WHERE name='Riyaziyyat və informatika'), 3),
  ('Fizika', 'FI', (SELECT id FROM departments WHERE name='Fizika və astronomiya'), 2),
  ('Kimya', 'KI', (SELECT id FROM departments WHERE name='Kimya və biologiya'), 2),
  ('Biologiya', 'BI', (SELECT id FROM departments WHERE name='Kimya və biologiya'), 2),
  ('Coğrafiya', 'CO', (SELECT id FROM departments WHERE name='Təbiət elmləri'), 2),
  ('Tarix', 'TA', (SELECT id FROM departments WHERE name='Humanitar fənlər'), 2),
  ('İngilis dili', 'EN', (SELECT id FROM departments WHERE name='Xarici dillər'), 3),
  ('Rus dili', 'RU', (SELECT id FROM departments WHERE name='Xarici dillər'), 2),
  ('İnformatika', 'IN', (SELECT id FROM departments WHERE name='Riyaziyyat və informatika'), 2),
  ('Fiziki tərbiyə', 'FT', (SELECT id FROM departments WHERE name='İncəsənət və idman'), 2),
  ('İncəsənət', 'IC', (SELECT id FROM departments WHERE name='İncəsənət və idman'), 1),
  ('Musiqi', 'MU', (SELECT id FROM departments WHERE name='İncəsənət və idman'), 1),
  ('Texnologiya', 'TE', (SELECT id FROM departments WHERE name='Texnologiya və layihələr'), 1),
  ('Həyat bilgisi', 'HB', (SELECT id FROM departments WHERE name='Humanitar fənlər'), 1),
  ('İkinci xarici dil', 'XD', (SELECT id FROM departments WHERE name='Xarici dillər'), 2),
  ('Astronomiya', 'AS', (SELECT id FROM departments WHERE name='Fizika və astronomiya'), 1),
  ('Ekologiya', 'EK', (SELECT id FROM departments WHERE name='Kimya və biologiya'), 1),
  ('Layihə əsaslı təlim', 'LA', (SELECT id FROM departments WHERE name='Texnologiya və layihələr'), 1)
ON CONFLICT (name) DO NOTHING;

-- Tədris illəri
INSERT INTO academic_years (name, start_date, end_date, is_active) VALUES
  ('2025–2026', '2025-09-15', '2026-06-20', false),
  ('2026–2027', '2026-09-15', '2027-06-20', true)
ON CONFLICT (name) DO NOTHING;

-- Yarımilliklər
INSERT INTO terms (academic_year_id, name, start_date, end_date, is_active)
SELECT ay.id, 'I yarımillik', DATE '2026-09-15', DATE '2027-01-25', true
FROM academic_years ay
WHERE ay.name = '2026–2027'
  AND NOT EXISTS (
    SELECT 1 FROM terms t WHERE t.academic_year_id = ay.id AND t.name = 'I yarımillik'
  );

INSERT INTO terms (academic_year_id, name, start_date, end_date, is_active)
SELECT ay.id, 'II yarımillik', DATE '2027-02-01', DATE '2027-06-15', false
FROM academic_years ay
WHERE ay.name = '2026–2027'
  AND NOT EXISTS (
    SELECT 1 FROM terms t WHERE t.academic_year_id = ay.id AND t.name = 'II yarımillik'
  );

-- Sinif səviyyələri 5–11
INSERT INTO grade_levels (level_no, name)
SELECT g, g || '-ci sinif'
FROM generate_series(5, 11) AS g
ON CONFLICT (level_no) DO NOTHING;

-- Dərs saatları
INSERT INTO lesson_periods (period_no, start_time, end_time) VALUES
  (1, '08:30', '09:15'),
  (2, '09:25', '10:10'),
  (3, '10:20', '11:05'),
  (4, '11:15', '12:00'),
  (5, '12:10', '12:55'),
  (6, '13:30', '14:15'),
  (7, '14:25', '15:10'),
  (8, '15:20', '16:05')
ON CONFLICT (period_no) DO NOTHING;

-- Otaqlar (40 sinif otağı + 8 xüsusi otaq)
INSERT INTO rooms (name, building, floor, capacity, room_type)
SELECT
  CASE
    WHEN g <= 40 THEN 'Otaq ' || (100 + g)
    WHEN g = 41 THEN 'Fizika laboratoriyası'
    WHEN g = 42 THEN 'Kimya laboratoriyası'
    WHEN g = 43 THEN 'Biologiya laboratoriyası'
    WHEN g = 44 THEN 'İnformatika laboratoriyası'
    WHEN g = 45 THEN 'Kitabxana'
    WHEN g = 46 THEN 'İdman zalı'
    WHEN g = 47 THEN 'Müəllimlər otağı'
    ELSE 'Direktor otağı'
  END,
  'Əsas bina',
  CASE WHEN g <= 40 THEN 1 + ((g - 1) / 20) ELSE 2 END,
  CASE WHEN g <= 40 THEN 30 WHEN g = 46 THEN 200 ELSE 25 END,
  CASE
    WHEN g IN (41, 42, 43, 44) THEN 'lab'
    WHEN g = 45 THEN 'library'
    WHEN g = 46 THEN 'gym'
    WHEN g IN (47, 48) THEN 'office'
    ELSE 'classroom'
  END
FROM generate_series(1, 48) AS g
ON CONFLICT (name) DO NOTHING;

-- Tətillər / bayramlar
INSERT INTO holidays (holiday_date, name, is_school_day) VALUES
  ('2026-11-08', 'Zəfər Günü', false),
  ('2026-12-31', 'Dünya Azərbaycanlılarının Həmrəylik Günü', false),
  ('2027-01-01', 'Yeni il', false),
  ('2027-01-02', 'Yeni il tətili', false),
  ('2027-03-08', 'Qadınlar Günü', false),
  ('2027-03-20', 'Novruz bayramı', false),
  ('2027-05-09', 'Faşizm üzərində qələbə günü', false),
  ('2027-05-28', 'Müstəqillik Günü', false)
ON CONFLICT (holiday_date) DO NOTHING;

-- Müəllimlər (64)
DO $$
DECLARE
  v_first text[] := ARRAY['Tariyel','Elçin','Vüqar','Rəşad','Nurlan','Kamran','Orxan','Fərid','Samir','Emin','Anar','Cavid','Ramin','Səbuhi','Xəyal','Murad','Tural','Zaur','Nicat','Elvin'];
  v_last  text[] := ARRAY['Məmmədov','Əliyev','Hüseynov','Quliyev','Rzayev','İsmayılov','Həsənov','Muradov','Sultanov','Qasımov','Babayev','Nəbiyev','Abbasov','Kərimov','Səfərov','Məlikov','Orucov','Vəliyev','Cəfərov','Əhmədov'];
  v_father text[] := ARRAY['Elçin','Vüqar','Rəşad','Tariyel','Nurlan','Kamran','Orxan','Fərid','Samir','Emin','Anar','Cavid','Ramin','Səbuhi','Xəyal','Murad','Tural','Zaur','Nicat','Elvin'];
  r record;
  v_subject_id bigint;
  v_index int;
  v_gender text;
  v_last_name text;
BEGIN
  FOR r IN SELECT g FROM generate_series(1,64) AS g LOOP
    v_index := ((r.g - 1) % 20) + 1;
    v_gender := CASE WHEN r.g % 3 = 0 THEN 'F' ELSE 'M' END;
    v_last_name := v_last[v_index] || CASE WHEN v_gender = 'F' THEN 'a' ELSE '' END;

    IF r.g <= 48 THEN
      v_subject_id := ((r.g - 1) / 3) + 1;
    ELSE
      v_subject_id := 17 + ((r.g - 49) / 4);
    END IF;

    INSERT INTO teachers (
      first_name, last_name, father_name, gender, birth_date,
      phone, email, hire_date, department_id, position, user_id
    )
    VALUES (
      v_first[v_index], v_last_name, v_father[v_index], v_gender,
      DATE '1980-01-01' + (r.g * 137 % 5000),
      '050-' || lpad((100 + r.g)::text, 3, '0') || '-' || lpad((10 + r.g)::text, 2, '0'),
      'muellim' || lpad(r.g::text, 2, '0') || '@mekteb.local',
      DATE '2015-09-01' + (r.g % 8) * 365,
      (SELECT department_id FROM subjects WHERE id = v_subject_id),
      'müəllim',
      (SELECT id FROM users WHERE username = 'muellim' || lpad(r.g::text, 2, '0'))
    )
    ON CONFLICT (email) DO NOTHING;
  END LOOP;
END
$$;

-- Digər işçilər (4)
INSERT INTO staff (
  first_name, last_name, father_name, gender, birth_date,
  phone, email, hire_date, department_id, position, user_id
)
VALUES
  ('Nərmin','Həsənova','Elçin','F','1988-04-12','050-200-01-01','staff01@mekteb.local','2018-09-01',1,'mühasib',(SELECT id FROM users WHERE username='staff01')),
  ('Aynur','Quliyeva','Vüqar','F','1990-07-19','050-200-01-02','staff02@mekteb.local','2019-09-01',4,'katibə',(SELECT id FROM users WHERE username='staff02')),
  ('Lalə','İsmayılova','Rəşad','F','1985-11-03','050-200-01-03','staff03@mekteb.local','2017-09-01',4,'kitabxanaçı',(SELECT id FROM users WHERE username='staff03')),
  ('Tural','Sultanov','Nurlan','M','1983-02-21','050-200-01-04','staff04@mekteb.local','2016-09-01',4,'psixoloq',(SELECT id FROM users WHERE username='staff04'))
ON CONFLICT (email) DO NOTHING;

-- 40 sinif: 5–9 siniflər 6, 10–11 siniflər 5 sinif
DO $$
DECLARE
  v_year_id bigint;
  r record;
  i int;
  v_class_no int := 0;
  v_letter text;
BEGIN
  SELECT id INTO v_year_id FROM academic_years WHERE is_active LIMIT 1;

  FOR r IN
    SELECT gl.id AS grade_id, gl.level_no,
           CASE WHEN gl.level_no <= 9 THEN 6 ELSE 5 END AS class_count
    FROM grade_levels gl
    ORDER BY gl.level_no
  LOOP
    FOR i IN 1..r.class_count LOOP
      v_class_no := v_class_no + 1;
      v_letter := chr(64 + i);

      INSERT INTO classes (
        academic_year_id, grade_level_id, name, code, capacity,
        homeroom_teacher_id, room_id
      )
      VALUES (
        v_year_id, r.grade_id, r.level_no::text || v_letter,
        r.level_no::text || v_letter, 30, v_class_no, v_class_no
      )
      ON CONFLICT (academic_year_id, name) DO NOTHING;
    END LOOP;
  END LOOP;
END
$$;

-- Yoxlama
SELECT
  (SELECT count(*) FROM roles) AS roles,
  (SELECT count(*) FROM permissions) AS permissions,
  (SELECT count(*) FROM users) AS users,
  (SELECT count(*) FROM departments) AS departments,
  (SELECT count(*) FROM subjects) AS subjects,
  (SELECT count(*) FROM teachers) AS teachers,
  (SELECT count(*) FROM staff) AS staff,
  (SELECT count(*) FROM classes) AS classes,
  (SELECT count(*) FROM rooms) AS rooms;
