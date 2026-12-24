\set ON_ERROR_STOP on

SET ROLE mekteb_owner;
SET search_path = mekteb, public;

DROP TABLE IF EXISTS temp_checks;

CREATE TEMP TABLE temp_checks (
  name     text,
  expected bigint,
  actual   bigint
);

INSERT INTO temp_checks (name, expected, actual) VALUES
  ('cədvəl sayı (55)', 55, (SELECT count(*)::bigint FROM information_schema.tables WHERE table_schema='mekteb' AND table_type='BASE TABLE')),
  ('view sayı (15)', 15, (SELECT count(*)::bigint FROM information_schema.views WHERE table_schema='mekteb')),
  ('funksiya sayı (12)', 12, (SELECT count(*)::bigint FROM information_schema.routines WHERE routine_schema='mekteb' AND routine_type='FUNCTION')),
  ('trigger sayı (7)', 7, (SELECT count(*)::bigint FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE NOT t.tgisinternal AND n.nspname='mekteb' AND t.tgname LIKE 'trg_%')),
  ('əlavə indeks sayı (28)', 28, (SELECT count(*)::bigint FROM pg_indexes WHERE schemaname='mekteb' AND indexname LIKE 'idx_%')),
  ('sinif sayı (40)', 40, (SELECT count(*)::bigint FROM classes)),
  ('şagird sayı (1000)', 1000, (SELECT count(*)::bigint FROM students)),
  ('aktiv şagird (1000)', 1000, (SELECT count(*)::bigint FROM students WHERE status='active')),
  ('müəllim sayı (64)', 64, (SELECT count(*)::bigint FROM teachers)),
  ('valideyn sayı (2000)', 2000, (SELECT count(*)::bigint FROM guardians)),
  ('şagird-valideyn əlaqəsi (2000)', 2000, (SELECT count(*)::bigint FROM student_guardians)),
  ('yazılma sayı (1000)', 1000, (SELECT count(*)::bigint FROM enrollments)),
  ('sinif-fənn təyinatı (516)', 516, (SELECT count(*)::bigint FROM class_subjects)),
  ('həftəlik saat cəmi (1131)', 1131, (SELECT COALESCE(sum(weekly_hours),0)::bigint FROM class_subjects)),
  ('dərs cədvəli (1131)', 1131, (SELECT count(*)::bigint FROM timetable_entries)),
  ('aktiv tədris ili (1)', 1, (SELECT count(*)::bigint FROM academic_years WHERE is_active)),
  ('fənn sayı (20)', 20, (SELECT count(*)::bigint FROM subjects)),
  ('otaq sayı (48)', 48, (SELECT count(*)::bigint FROM rooms)),
  ('şöbə sayı (8)', 8, (SELECT count(*)::bigint FROM departments)),
  ('istifadəçi sayı (70)', 70, (SELECT count(*)::bigint FROM users)),
  ('rol sayı (8)', 8, (SELECT count(*)::bigint FROM roles)),
  ('icazə sayı (15)', 15, (SELECT count(*)::bigint FROM permissions)),
  ('25 şagirdli sinif (40)', 40, (SELECT count(*)::bigint FROM (SELECT class_id FROM students GROUP BY class_id HAVING count(*)=25) x)),
  ('sinifdə dərs konflikti (0)', 0, (SELECT count(*)::bigint FROM (SELECT class_id, day_of_week, period_no FROM timetable_entries GROUP BY 1,2,3 HAVING count(*)>1) x)),
  ('müəllimdə dərs konflikti (0)', 0, (SELECT count(*)::bigint FROM (SELECT teacher_id, day_of_week, period_no FROM timetable_entries GROUP BY 1,2,3 HAVING count(*)>1) x)),
  ('otaqda dərs konflikti (0)', 0, (SELECT count(*)::bigint FROM (SELECT room_id, day_of_week, period_no FROM timetable_entries GROUP BY 1,2,3 HAVING count(*)>1) x)),
  ('sağlamlıq kartı (1000)', 1000, (SELECT count(*)::bigint FROM health_records)),
  ('davamiyyət (1500)', 1500, (SELECT count(*)::bigint FROM attendance)),
  ('qiymətləndirmə (516)', 516, (SELECT count(*)::bigint FROM assessments)),
  ('qiymət (900)', 900, (SELECT count(*)::bigint FROM grades)),
  ('imtahan cədvəli (80)', 80, (SELECT count(*)::bigint FROM exam_schedules)),
  ('imtahan nəticəsi (600)', 600, (SELECT count(*)::bigint FROM exam_results)),
  ('ev tapşırığı (516)', 516, (SELECT count(*)::bigint FROM homework)),
  ('ev tapşırığı təqdimatı (300)', 300, (SELECT count(*)::bigint FROM homework_submissions)),
  ('dərs planı (200)', 200, (SELECT count(*)::bigint FROM lesson_plans)),
  ('şagird qeydi (100)', 100, (SELECT count(*)::bigint FROM student_notes)),
  ('davranış hadisəsi (50)', 50, (SELECT count(*)::bigint FROM behavior_incidents)),
  ('valideyn görüşü (50)', 50, (SELECT count(*)::bigint FROM parent_meetings)),
  ('şagird sənədi (200)', 200, (SELECT count(*)::bigint FROM student_documents)),
  ('transfer (5)', 5, (SELECT count(*)::bigint FROM student_transfers)),
  ('şagird ödənişi (1000)', 1000, (SELECT count(*)::bigint FROM student_fees)),
  ('ödəniş (500)', 500, (SELECT count(*)::bigint FROM payments)),
  ('ödəniş cəmi (250000)', 250000, (SELECT COALESCE(sum(amount),0)::bigint FROM payments)),
  ('qismən ödənilmiş (500)', 500, (SELECT count(*)::bigint FROM student_fees WHERE status='partial')),
  ('gözləyən ödəniş (500)', 500, (SELECT count(*)::bigint FROM student_fees WHERE status='pending')),
  ('xərc (20)', 20, (SELECT count(*)::bigint FROM expenses)),
  ('kitab (100)', 100, (SELECT count(*)::bigint FROM books)),
  ('kitab ixracı (100)', 100, (SELECT count(*)::bigint FROM book_loans)),
  ('avtomobil (4)', 4, (SELECT count(*)::bigint FROM vehicles)),
  ('marşrut (8)', 8, (SELECT count(*)::bigint FROM routes)),
  ('dayanacaq (32)', 32, (SELECT count(*)::bigint FROM route_stops)),
  ('nəqliyyatda şagird (300)', 300, (SELECT count(*)::bigint FROM student_transport)),
  ('yemək planı (3)', 3, (SELECT count(*)::bigint FROM meal_plans)),
  ('yemək abunəsi (300)', 300, (SELECT count(*)::bigint FROM student_meals)),
  ('elan (10)', 10, (SELECT count(*)::bigint FROM announcements)),
  ('tədbir (5)', 5, (SELECT count(*)::bigint FROM events)),
  ('tədbir iştirakçısı (50)', 50, (SELECT count(*)::bigint FROM event_participants)),
  ('klub (10)', 10, (SELECT count(*)::bigint FROM clubs)),
  ('klub üzvü (100)', 100, (SELECT count(*)::bigint FROM club_members)),
  ('bildiriş (100)', 100, (SELECT count(*)::bigint FROM notifications)),
  ('əlavə fayl (20)', 20, (SELECT count(*)::bigint FROM attachments)),
  ('audit yazısı (1000)', 1000, (SELECT count(*)::bigint FROM audit_log)),
  ('v_active_students (1000)', 1000, (SELECT count(*)::bigint FROM v_active_students)),
  ('v_class_roster (1000)', 1000, (SELECT count(*)::bigint FROM v_class_roster)),
  ('v_timetable (1131)', 1131, (SELECT count(*)::bigint FROM v_timetable)),
  ('v_teacher_workload (64)', 64, (SELECT count(*)::bigint FROM v_teacher_workload)),
  ('v_upcoming_exams (80)', 80, (SELECT count(*)::bigint FROM v_upcoming_exams)),
  ('v_outstanding_fees (1000)', 1000, (SELECT count(*)::bigint FROM v_outstanding_fees)),
  ('v_finance_summary (1000)', 1000, (SELECT count(*)::bigint FROM v_finance_summary)),
  ('v_library_loans (100)', 100, (SELECT count(*)::bigint FROM v_library_loans)),
  ('v_transport_students (300)', 300, (SELECT count(*)::bigint FROM v_transport_students)),
  ('v_grade_averages (300)', 300, (SELECT count(*)::bigint FROM v_grade_averages)),
  ('v_attendance_daily (60)', 60, (SELECT count(*)::bigint FROM v_attendance_daily)),
  ('v_student_attendance_summary (1000)', 1000, (SELECT count(*)::bigint FROM v_student_attendance_summary)),
  ('aktiv tədris ili id (2)', 2, (SELECT fn_current_academic_year()::bigint)),
  ('müəllim 1 həftəlik saat (18)', 18, (SELECT fn_teacher_weekly_hours(1)::bigint)),
  ('şagird 1 ortalama (59)', 59, (SELECT fn_student_average(1,1)::bigint)),
  ('şagird 1 davamiyyət (100)', 100, (SELECT fn_attendance_rate(1,1)::bigint)),
  ('şagird 1 balans (2000)', 2000, (SELECT fn_fee_balance(1)::bigint)),
  ('axtarış nəticəsi (50)', 50, (SELECT count(*)::bigint FROM fn_search_student('Məmməd'))),
  ('app students SELECT (1)', 1, (SELECT has_table_privilege('mekteb_app','mekteb.students','SELECT')::int::bigint)),
  ('app students INSERT (1)', 1, (SELECT has_table_privilege('mekteb_app','mekteb.students','INSERT')::int::bigint)),
  ('ro students SELECT (1)', 1, (SELECT has_table_privilege('mekteb_ro','mekteb.students','SELECT')::int::bigint)),
  ('ro students INSERT (0)', 0, (SELECT has_table_privilege('mekteb_ro','mekteb.students','INSERT')::int::bigint)),
  ('app funksiya EXECUTE (1)', 1, (SELECT has_function_privilege('mekteb_app','mekteb.fn_current_academic_year()','EXECUTE')::int::bigint));

-- Yekun: bütün yoxlamalar
SELECT name, expected, actual, (expected = actual) AS ok
FROM temp_checks
ORDER BY name;

SELECT count(*) FILTER (WHERE expected <> actual) AS failed_checks
FROM temp_checks;

SELECT name, expected, actual
FROM temp_checks
WHERE expected <> actual
ORDER BY name;
