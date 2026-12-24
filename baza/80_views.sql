\set ON_ERROR_STOP on

SET ROLE mekteb_owner;
SET search_path = mekteb, public;

-- 1. Aktiv şagirdlər
CREATE OR REPLACE VIEW v_active_students AS
SELECT
  s.id,
  s.first_name,
  s.last_name,
  s.father_name,
  s.gender,
  s.birth_date,
  s.status,
  s.class_id,
  c.name AS class_name,
  gl.name AS grade_name
FROM students s
LEFT JOIN classes c ON c.id = s.class_id
LEFT JOIN grade_levels gl ON gl.id = c.grade_level_id
WHERE s.status = 'active';

-- 2. Şagird kartı (valideyn sayı ilə)
CREATE OR REPLACE VIEW v_student_details AS
SELECT
  s.id,
  s.first_name,
  s.last_name,
  s.father_name,
  s.gender,
  s.birth_date,
  s.national_id,
  s.status,
  s.class_id,
  c.name AS class_name,
  gl.name AS grade_name,
  (SELECT count(*) FROM student_guardians sg WHERE sg.student_id = s.id) AS guardian_count
FROM students s
LEFT JOIN classes c ON c.id = s.class_id
LEFT JOIN grade_levels gl ON gl.id = c.grade_level_id;

-- 3. Sinif şagird siyahısı
CREATE OR REPLACE VIEW v_class_roster AS
SELECT
  c.id AS class_id,
  c.name AS class_name,
  s.id AS student_id,
  s.first_name,
  s.last_name,
  s.status
FROM classes c
JOIN students s ON s.class_id = c.id;

-- 4. Sinif–fənn–müəllim təyinatı
CREATE OR REPLACE VIEW v_class_subjects AS
SELECT
  cs.id AS class_subject_id,
  c.name AS class_name,
  sub.name AS subject_name,
  t.first_name || ' ' || t.last_name AS teacher_name,
  cs.weekly_hours,
  cs.is_active
FROM class_subjects cs
JOIN classes c ON c.id = cs.class_id
JOIN subjects sub ON sub.id = cs.subject_id
JOIN teachers t ON t.id = cs.teacher_id;

-- 5. Müəllim yükü (həftəlik saat)
CREATE OR REPLACE VIEW v_teacher_workload AS
SELECT
  t.id AS teacher_id,
  t.first_name || ' ' || t.last_name AS teacher_name,
  COALESCE(sum(cs.weekly_hours), 0) AS weekly_hours,
  count(cs.id) AS class_subject_count
FROM teachers t
LEFT JOIN class_subjects cs ON cs.teacher_id = t.id AND cs.is_active
GROUP BY t.id, t.first_name, t.last_name;

-- 6. Müəllimin dərs cədvəli
CREATE OR REPLACE VIEW v_teacher_timetable AS
SELECT
  te.id,
  te.teacher_id,
  t.first_name || ' ' || t.last_name AS teacher_name,
  te.day_of_week,
  te.period_no,
  c.name AS class_name,
  sub.name AS subject_name,
  r.name AS room_name
FROM timetable_entries te
JOIN teachers t ON t.id = te.teacher_id
JOIN class_subjects cs ON cs.id = te.class_subject_id
JOIN classes c ON c.id = te.class_id
JOIN subjects sub ON sub.id = cs.subject_id
LEFT JOIN rooms r ON r.id = te.room_id;

-- 7. Sinfin dərs cədvəli
CREATE OR REPLACE VIEW v_timetable AS
SELECT
  te.id,
  te.academic_year_id,
  c.name AS class_name,
  te.day_of_week,
  te.period_no,
  sub.name AS subject_name,
  t.first_name || ' ' || t.last_name AS teacher_name,
  r.name AS room_name
FROM timetable_entries te
JOIN classes c ON c.id = te.class_id
JOIN class_subjects cs ON cs.id = te.class_subject_id
JOIN subjects sub ON sub.id = cs.subject_id
JOIN teachers t ON t.id = te.teacher_id
LEFT JOIN rooms r ON r.id = te.room_id;

-- 8. Günlük davamiyyət xülasəsi
CREATE OR REPLACE VIEW v_attendance_daily AS
SELECT
  a.attendance_date,
  a.class_id,
  c.name AS class_name,
  count(*) AS total,
  count(*) FILTER (WHERE a.status = 'present') AS present,
  count(*) FILTER (WHERE a.status = 'absent') AS absent,
  count(*) FILTER (WHERE a.status = 'late') AS late,
  count(*) FILTER (WHERE a.status IN ('excused','sick')) AS excused
FROM attendance a
JOIN classes c ON c.id = a.class_id
GROUP BY a.attendance_date, a.class_id, c.name;

-- 9. Şagirdin davamiyyət xülasəsi
CREATE OR REPLACE VIEW v_student_attendance_summary AS
SELECT
  s.id AS student_id,
  s.first_name || ' ' || s.last_name AS student_name,
  count(a.id) AS total_lessons,
  count(*) FILTER (WHERE a.status = 'present') AS present_lessons,
  count(*) FILTER (WHERE a.status = 'absent') AS absent_lessons,
  count(*) FILTER (WHERE a.status = 'late') AS late_lessons,
  count(*) FILTER (WHERE a.status IN ('excused','sick')) AS excused_lessons,
  round(
    100.0 * count(*) FILTER (WHERE a.status IN ('present','excused')) /
    NULLIF(count(a.id), 0), 2
  ) AS attendance_rate
FROM students s
LEFT JOIN attendance a ON a.student_id = s.id
GROUP BY s.id, s.first_name, s.last_name;

-- 10. Qiymət ortalaması
CREATE OR REPLACE VIEW v_grade_averages AS
SELECT
  g.student_id,
  g.term_id,
  count(g.id) AS grade_count,
  round(avg(g.score), 2) AS average_score,
  min(g.score) AS min_score,
  max(g.score) AS max_score
FROM grades g
GROUP BY g.student_id, g.term_id;

-- 11. Maliyyə xülasəsi
CREATE OR REPLACE VIEW v_finance_summary AS
SELECT
  sf.student_id,
  sum(sf.amount_due) AS total_due,
  sum(sf.discount) AS total_discount,
  sum(sf.amount_paid) AS total_paid,
  sum(sf.amount_due - sf.discount - sf.amount_paid) AS balance
FROM student_fees sf
WHERE sf.status <> 'cancelled'
GROUP BY sf.student_id;

-- 12. Ödənilməmiş ödənişlər
CREATE OR REPLACE VIEW v_outstanding_fees AS
SELECT
  sf.id AS student_fee_id,
  sf.student_id,
  s.first_name || ' ' || s.last_name AS student_name,
  ft.name AS fee_name,
  sf.amount_due,
  sf.discount,
  sf.amount_paid,
  (sf.amount_due - sf.discount - sf.amount_paid) AS balance,
  sf.due_date,
  sf.status
FROM student_fees sf
JOIN students s ON s.id = sf.student_id
JOIN fee_types ft ON ft.id = sf.fee_type_id
WHERE sf.status <> 'cancelled'
  AND (sf.amount_due - sf.discount - sf.amount_paid) > 0;

-- 13. Kitabxana ixracı
CREATE OR REPLACE VIEW v_library_loans AS
SELECT
  bl.id,
  b.title AS book_title,
  bl.student_id,
  bl.teacher_id,
  CASE
    WHEN bl.student_id IS NOT NULL THEN s.first_name || ' ' || s.last_name
    WHEN bl.teacher_id IS NOT NULL THEN t.first_name || ' ' || t.last_name
    ELSE NULL
  END AS borrower_name,
  bl.checked_out_at,
  bl.due_date,
  bl.returned_at,
  bl.status
FROM book_loans bl
JOIN books b ON b.id = bl.book_id
LEFT JOIN students s ON s.id = bl.student_id
LEFT JOIN teachers t ON t.id = bl.teacher_id;

-- 14. Nəqliyyatda olan şagirdlər
CREATE OR REPLACE VIEW v_transport_students AS
SELECT
  st.id,
  r.name AS route_name,
  rs.stop_name,
  st.direction,
  s.id AS student_id,
  s.first_name || ' ' || s.last_name AS student_name,
  c.name AS class_name
FROM student_transport st
JOIN routes r ON r.id = st.route_id
LEFT JOIN route_stops rs ON rs.id = st.stop_id
JOIN students s ON s.id = st.student_id
LEFT JOIN classes c ON c.id = s.class_id
WHERE st.is_active;

-- 15. Yaxınlaşan imtahanlar
CREATE OR REPLACE VIEW v_upcoming_exams AS
SELECT
  es.id,
  es.exam_date,
  es.start_time,
  es.end_time,
  c.name AS class_name,
  sub.name AS subject_name,
  r.name AS room_name,
  (es.exam_date - CURRENT_DATE) AS days_until
FROM exam_schedules es
JOIN classes c ON c.id = es.class_id
JOIN subjects sub ON sub.id = es.subject_id
LEFT JOIN rooms r ON r.id = es.room_id
WHERE es.exam_date >= CURRENT_DATE;

-- Yoxlama: 15 view olmalıdır.
SELECT count(*) AS view_count
FROM information_schema.views
WHERE table_schema = 'mekteb';
