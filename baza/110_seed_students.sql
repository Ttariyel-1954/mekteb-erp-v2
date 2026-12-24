\set ON_ERROR_STOP on

SET ROLE mekteb_owner;
SET search_path = mekteb, public;

-- 1000 şagird: 40 sinif × 25 şagird
DO $$
DECLARE
  v_male_first text[] := ARRAY['Əli','Vüqar','Elvin','Rəşad','Tariyel','Nurlan','Kamran','Orxan','Fərid','Samir','Emin','Anar','Cavid','Ramin','Səbuhi','Xəyal','Murad','Tural','Zaur','Nicat'];
  v_female_first text[] := ARRAY['Aysel','Nigar','Leyla','Günel','Sevinc','Aynur','Türkan','Lalə','Nərmin','Gülnar','Şəbnəm','Aytən','Nurlana','Sabina','İlahə','Fidan','Zeynəb','Aygün','Xatirə','Rəna'];
  v_last text[] := ARRAY['Məmmədov','Əliyev','Hüseynov','Quliyev','Rzayev','İsmayılov','Həsənov','Muradov','Sultanov','Qasımov','Babayev','Nəbiyev','Abbasov','Kərimov','Səfərov','Məlikov','Orucov','Vəliyev','Cəfərov','Əhmədov'];
  v_father text[] := ARRAY['Elçin','Vüqar','Rəşad','Tariyel','Nurlan','Kamran','Orxan','Fərid','Samir','Emin','Anar','Cavid','Ramin','Səbuhi','Xəyal','Murad','Tural','Zaur','Nicat','Elvin'];
  r record;
  j int;
  v_no int;
  v_index int;
  v_gender text;
  v_first text;
  v_last_name text;
BEGIN
  FOR r IN SELECT id AS class_id FROM classes ORDER BY id LOOP
    FOR j IN 1..25 LOOP
      v_no := (r.class_id - 1) * 25 + j;
      v_index := ((v_no - 1) % 20) + 1;
      v_gender := CASE WHEN v_no % 2 = 0 THEN 'F' ELSE 'M' END;
      v_first := CASE WHEN v_gender = 'F' THEN v_female_first[v_index] ELSE v_male_first[v_index] END;
      v_last_name := v_last[v_index] || CASE WHEN v_gender = 'F' THEN 'a' ELSE '' END;

      INSERT INTO students (
        first_name, last_name, father_name, gender, birth_date,
        national_id, class_id, admission_date, status,
        address, phone, email
      )
      VALUES (
        v_first, v_last_name, v_father[v_index], v_gender,
        DATE '2010-01-01' + ((v_no * 37) % 2000),
        'SV' || lpad(v_no::text, 8, '0'),
        r.class_id,
        DATE '2026-09-15',
        'active',
        'Bakı şəhəri, ' || (10 + (v_no % 40)) || '-ci məhəllə',
        '055-' || lpad((100 + (v_no % 900))::text, 3, '0') || '-' || lpad((10 + (v_no % 80))::text, 2, '0'),
        'sagird' || lpad(v_no::text, 5, '0') || '@mekteb.local'
      )
      ON CONFLICT (national_id) DO NOTHING;
    END LOOP;
  END LOOP;
END
$$;

-- 2000 valideyn: hər şagird üçün ana + ata
DO $$
DECLARE
  v_male_first text[] := ARRAY['Elçin','Vüqar','Rəşad','Tariyel','Nurlan','Kamran','Orxan','Fərid','Samir','Emin','Anar','Cavid','Ramin','Səbuhi','Xəyal','Murad','Tural','Zaur','Nicat','Elvin'];
  v_female_first text[] := ARRAY['Aysel','Nigar','Leyla','Günel','Sevinc','Aynur','Türkan','Lalə','Nərmin','Gülnar','Şəbnəm','Aytən','Nurlana','Sabina','İlahə','Fidan','Zeynəb','Aygün','Xatirə','Rəna'];
  v_father text[] := ARRAY['Elçin','Vüqar','Rəşad','Tariyel','Nurlan','Kamran','Orxan','Fərid','Samir','Emin','Anar','Cavid','Ramin','Səbuhi','Xəyal','Murad','Tural','Zaur','Nicat','Elvin'];
  r record;
  v_gid bigint;
  v_index int;
BEGIN
  FOR r IN
    SELECT s.id, s.last_name, s.father_name,
           row_number() OVER (ORDER BY s.id) AS rn
    FROM students s
    ORDER BY s.id
  LOOP
    v_index := ((r.rn - 1) % 20) + 1;

    IF NOT EXISTS (
      SELECT 1 FROM student_guardians sg
      WHERE sg.student_id = r.id AND sg.relation = 'mother'
    ) THEN
      INSERT INTO guardians (
        first_name, last_name, father_name, gender, phone, email,
        occupation, workplace, address
      )
      VALUES (
        v_female_first[v_index], r.last_name, r.father_name, 'F',
        '050-' || lpad((300 + r.rn % 600)::text, 3, '0') || '-01',
        'valideyn' || lpad(r.rn::text, 5, '0') || '_ana@mekteb.local',
        'işçi', 'müəssisə', 'Bakı'
      )
      RETURNING id INTO v_gid;

      INSERT INTO student_guardians (student_id, guardian_id, relation, is_primary, can_pickup)
      VALUES (r.id, v_gid, 'mother', true, true)
      ON CONFLICT (student_id, guardian_id) DO NOTHING;
    END IF;

    IF NOT EXISTS (
      SELECT 1 FROM student_guardians sg
      WHERE sg.student_id = r.id AND sg.relation = 'father'
    ) THEN
      INSERT INTO guardians (
        first_name, last_name, father_name, gender, phone, email,
        occupation, workplace, address
      )
      VALUES (
        v_male_first[v_index], r.last_name, r.father_name, 'M',
        '050-' || lpad((300 + r.rn % 600)::text, 3, '0') || '-02',
        'valideyn' || lpad(r.rn::text, 5, '0') || '_ata@mekteb.local',
        'işçi', 'müəssisə', 'Bakı'
      )
      RETURNING id INTO v_gid;

      INSERT INTO student_guardians (student_id, guardian_id, relation, is_primary, can_pickup)
      VALUES (r.id, v_gid, 'father', false, true)
      ON CONFLICT (student_id, guardian_id) DO NOTHING;
    END IF;
  END LOOP;
END
$$;

-- 1000 yazılma
INSERT INTO enrollments (student_id, academic_year_id, class_id, start_date, status)
SELECT
  s.id,
  ay.id,
  s.class_id,
  DATE '2026-09-15',
  'active'
FROM students s
CROSS JOIN academic_years ay
WHERE ay.is_active
ON CONFLICT (student_id, academic_year_id) DO NOTHING;

-- 1000 sağlamlıq kartı
INSERT INTO health_records (student_id, blood_type, allergies, notes)
SELECT
  s.id,
  (ARRAY['A+','A-','B+','B-','O+','O-','AB+','AB-'])[1 + (s.id % 8)],
  CASE WHEN s.id % 17 = 0 THEN 'Süd zülalı' ELSE NULL END,
  'İlkin tibbi baxış'
FROM students s
ON CONFLICT (student_id) DO NOTHING;

-- 516 sinif–fənn təyinatı: 36 sinif 13 fənn, 4 sinif 12 fənn
DO $$
DECLARE
  r record;
  j int;
  v_subject_id bigint;
  v_subject_count int;
  v_counter int := 0;
  v_weekly int;
  v_pool_start int;
  v_pool_size int;
  v_teacher_id int;
BEGIN
  FOR r IN SELECT id AS class_id FROM classes ORDER BY id LOOP
    v_subject_count := CASE WHEN r.class_id <= 36 THEN 13 ELSE 12 END;

    FOR j IN 0..(v_subject_count - 1) LOOP
      v_subject_id := ((r.class_id * 7 + j) % 20) + 1;
      v_counter := v_counter + 1;
      v_weekly := CASE WHEN v_counter <= 99 THEN 3 ELSE 2 END;

      IF v_subject_id <= 16 THEN
        v_pool_start := (v_subject_id - 1) * 3 + 1;
        v_pool_size := 3;
      ELSE
        v_pool_start := 48 + (v_subject_id - 17) * 4 + 1;
        v_pool_size := 4;
      END IF;

      v_teacher_id := v_pool_start + ((r.class_id + j) % v_pool_size);

      INSERT INTO class_subjects (class_id, subject_id, teacher_id, weekly_hours)
      VALUES (r.class_id, v_subject_id, v_teacher_id, v_weekly)
      ON CONFLICT (class_id, subject_id) DO NOTHING;
    END LOOP;
  END LOOP;
END
$$;

-- 1131 həftəlik dərs: hər class_subject üçün weekly_hours sayda dərs
DO $$
DECLARE
  r record;
  k int;
  v_year bigint;
  v_room_id bigint;
  v_day int;
  v_period int;
BEGIN
  IF EXISTS (SELECT 1 FROM timetable_entries LIMIT 1) THEN
    RAISE NOTICE 'Timetable artıq doldurulub, bu addım keçilir.';
    RETURN;
  END IF;

  SELECT id INTO v_year FROM academic_years WHERE is_active LIMIT 1;

  FOR r IN
    SELECT cs.id, cs.class_id, cs.teacher_id, cs.weekly_hours
    FROM class_subjects cs
    ORDER BY cs.id
  LOOP
    SELECT room_id INTO v_room_id FROM classes WHERE id = r.class_id;
    FOR k IN 1..r.weekly_hours LOOP
      SELECT d.day, p.period
      INTO v_day, v_period
      FROM generate_series(1,5) AS d(day)
      CROSS JOIN generate_series(1,8) AS p(period)
      WHERE NOT EXISTS (
        SELECT 1
        FROM timetable_entries te
        WHERE te.academic_year_id = v_year
          AND te.day_of_week = d.day
          AND te.period_no = p.period
          AND (
            te.class_id = r.class_id
            OR te.teacher_id = r.teacher_id
            OR te.room_id = v_room_id
          )
      )
      ORDER BY ((d.day * 8 + p.period + r.class_id + k) % 40), d.day, p.period
      LIMIT 1;

      IF v_day IS NULL THEN
        RAISE EXCEPTION 'Uyğun boş saat tapılmadı: class_subject_id=%, k=%', r.id, k;
      END IF;

      INSERT INTO timetable_entries (
        academic_year_id, class_id, class_subject_id,
        teacher_id, room_id, day_of_week, period_no
      )
      VALUES (
        v_year, r.class_id, r.id,
        r.teacher_id, v_room_id, v_day, v_period
      );
    END LOOP;
  END LOOP;
END
$$;

-- Yoxlama
SELECT
  (SELECT count(*) FROM students) AS students,
  (SELECT count(*) FROM guardians) AS guardians,
  (SELECT count(*) FROM student_guardians) AS student_guardians,
  (SELECT count(*) FROM enrollments) AS enrollments,
  (SELECT count(*) FROM health_records) AS health_records,
  (SELECT count(*) FROM class_subjects) AS class_subjects,
  (SELECT sum(weekly_hours) FROM class_subjects) AS weekly_hours,
  (SELECT count(*) FROM timetable_entries) AS timetable_entries;
