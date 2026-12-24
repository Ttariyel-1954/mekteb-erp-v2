\set ON_ERROR_STOP on

SET ROLE mekteb_owner;
SET search_path = mekteb, public;

-- 1) Davamiyyət: 300 şagird × 5 gün = 1500
INSERT INTO attendance (
  student_id, class_id, attendance_date, period_no, status, recorded_by
)
SELECT
  s.id,
  s.class_id,
  DATE '2026-12-01' + d,
  1,
  CASE
    WHEN (s.id + d) % 7 = 0 THEN 'absent'
    WHEN (s.id + d) % 11 = 0 THEN 'late'
    WHEN (s.id + d) % 23 = 0 THEN 'excused'
    ELSE 'present'
  END,
  (SELECT id FROM users WHERE username = 'admin')
FROM students s
CROSS JOIN generate_series(0,4) AS d
WHERE s.id <= 300
ON CONFLICT (student_id, attendance_date, period_no) DO NOTHING;

-- 2) Qiymətləndirmə başlıqları: 516 class_subject üçün bir test
INSERT INTO assessments (
  class_subject_id, term_id, name, assessment_type, max_score,
  weight, assessment_date, is_published
)
SELECT
  cs.id,
  t.id,
  'I yarımillik test 1',
  'test',
  100,
  1,
  DATE '2026-10-15' + (cs.id % 20)::int,
  true
FROM class_subjects cs
CROSS JOIN terms t
WHERE t.name = 'I yarımillik'
  AND t.academic_year_id = (SELECT id FROM academic_years WHERE is_active)
  AND NOT EXISTS (
    SELECT 1 FROM assessments a
    WHERE a.class_subject_id = cs.id
      AND a.term_id = t.id
      AND a.name = 'I yarımillik test 1'
  );

-- 3) Qiymətlər: ilk 300 şagirdin hər biri üçün 3 fənn = 900
INSERT INTO grades (
  student_id, class_subject_id, term_id, assessment_type,
  score, max_score, grade_date, recorded_by
)
SELECT
  s.id,
  cs.id,
  t.id,
  'test',
  50 + ((s.id * 7 + cs.id) % 51),
  100,
  DATE '2026-10-20',
  (SELECT id FROM users WHERE username = 'admin')
FROM students s
JOIN LATERAL (
  SELECT id
  FROM class_subjects
  WHERE class_id = s.class_id
  ORDER BY id
  LIMIT 3
) AS cs ON true
CROSS JOIN terms t
WHERE s.id <= 300
  AND t.name = 'I yarımillik'
  AND t.academic_year_id = (SELECT id FROM academic_years WHERE is_active)
ON CONFLICT (student_id, class_subject_id, term_id, assessment_type, grade_date)
DO NOTHING;

-- 4) İmtahan cədvəli: 40 sinif × 2 fənn = 80
INSERT INTO exam_schedules (
  academic_year_id, term_id, class_id, subject_id,
  exam_date, start_time, end_time, room_id, max_score, is_published
)
SELECT
  (SELECT id FROM academic_years WHERE is_active),
  t.id,
  c.id,
  cs.subject_id,
  DATE '2027-01-10' + ((cs.row_no - 1) * 2)::int,
  TIME '10:00',
  TIME '11:30',
  c.room_id,
  100,
  true
FROM classes c
CROSS JOIN LATERAL (
  SELECT cs.subject_id, row_number() OVER (ORDER BY cs.id) AS row_no
  FROM class_subjects cs
  WHERE cs.class_id = c.id
  ORDER BY cs.id
  LIMIT 2
) AS cs
CROSS JOIN terms t
WHERE t.name = 'I yarımillik'
  AND t.academic_year_id = (SELECT id FROM academic_years WHERE is_active)
  AND NOT EXISTS (
    SELECT 1 FROM exam_schedules es
    WHERE es.class_id = c.id
      AND es.subject_id = cs.subject_id
      AND es.term_id = t.id
      AND es.exam_date = DATE '2027-01-10' + ((cs.row_no - 1) * 2)::int
  );

-- 5) İmtahan nəticələri: ilk 300 şagird × 2 imtahan = 600
INSERT INTO exam_results (exam_schedule_id, student_id, score, is_present)
SELECT
  es.id,
  s.id,
  50 + ((s.id + es.id) % 51),
  true
FROM students s
JOIN exam_schedules es ON es.class_id = s.class_id
WHERE s.id <= 300
ON CONFLICT (exam_schedule_id, student_id) DO NOTHING;

-- 6) Ev tapşırığı: 516 class_subject üçün bir tapşırıq
INSERT INTO homework (
  class_subject_id, title, description, due_date, max_score, created_by
)
SELECT
  cs.id,
  'Ev tapşırığı 1',
  'Dərslikdəki mövzunun təkrarı',
  DATE '2026-12-20',
  100,
  (SELECT id FROM users WHERE username = 'admin')
FROM class_subjects cs
WHERE NOT EXISTS (
  SELECT 1 FROM homework h
  WHERE h.class_subject_id = cs.id
    AND h.title = 'Ev tapşırığı 1'
    AND h.due_date = DATE '2026-12-20'
);

-- 7) Ev tapşırığı təqdimatı: ilk 300 şagird = 300
INSERT INTO homework_submissions (
  homework_id, student_id, submitted_at, content, status
)
SELECT
  h.id,
  s.id,
  TIMESTAMPTZ '2026-12-18 12:00:00+04',
  'Tapşırıq təqdim edildi',
  'submitted'
FROM students s
JOIN LATERAL (
  SELECT h.id
  FROM homework h
  JOIN class_subjects cs ON cs.id = h.class_subject_id
  WHERE cs.class_id = s.class_id
  ORDER BY h.id
  LIMIT 1
) AS h ON true
WHERE s.id <= 300
ON CONFLICT (homework_id, student_id) DO NOTHING;

-- 8) Dərs planları: 100 class_subject × 2 həftə = 200
INSERT INTO lesson_plans (
  class_subject_id, term_id, week_no, topic, objectives, created_by
)
SELECT
  cs.id,
  t.id,
  w.week_no,
  'Mövzu ' || w.week_no,
  'Məqsəd: mövzunu mənimsəmək',
  (SELECT id FROM users WHERE username = 'admin')
FROM class_subjects cs
CROSS JOIN (VALUES (1), (2)) AS w(week_no)
CROSS JOIN terms t
WHERE cs.id <= 100
  AND t.name = 'I yarımillik'
  AND t.academic_year_id = (SELECT id FROM academic_years WHERE is_active)
ON CONFLICT (class_subject_id, term_id, week_no) DO NOTHING;

-- 9) Şagird qeydləri: 100
INSERT INTO student_notes (
  student_id, teacher_id, note_date, category, note, is_private
)
SELECT
  s.id,
  ((s.id - 1) % 64) + 1,
  DATE '2026-11-01' + (s.id % 30)::int,
  'academic',
  'Dərslərdə fəaldır.',
  false
FROM students s
WHERE s.id <= 100
  AND NOT EXISTS (
    SELECT 1 FROM student_notes n
    WHERE n.student_id = s.id
      AND n.note = 'Dərslərdə fəaldır.'
  );

-- 10) Davranış hadisələri: 50
INSERT INTO behavior_incidents (
  student_id, incident_date, incident_type, description,
  severity, action_taken, reported_by
)
SELECT
  s.id,
  DATE '2026-11-10' + (s.id % 10)::int,
  'dərsə gecikmə',
  'Dərsə 5 dəqiqə gecikmə',
  CASE WHEN s.id % 5 = 0 THEN 'medium' ELSE 'low' END,
  'Müəllimlə söhbət',
  ((s.id - 1) % 64) + 1
FROM students s
WHERE s.id <= 50
  AND NOT EXISTS (
    SELECT 1 FROM behavior_incidents b
    WHERE b.student_id = s.id
      AND b.incident_date = DATE '2026-11-10' + (s.id % 10)::int
      AND b.incident_type = 'dərsə gecikmə'
  );

-- 11) Valideyn görüşləri: 50
INSERT INTO parent_meetings (
  student_id, guardian_id, teacher_id, meeting_date,
  topic, notes, next_meeting_at
)
SELECT
  s.id,
  (SELECT sg.guardian_id FROM student_guardians sg WHERE sg.student_id = s.id ORDER BY sg.id LIMIT 1),
  ((s.id - 1) % 64) + 1,
  TIMESTAMPTZ '2026-12-15 15:00:00+04',
  'I yarımillik nəticələri',
  'Valideynlə müzakirə edildi',
  TIMESTAMPTZ '2027-02-15 15:00:00+04'
FROM students s
WHERE s.id <= 50
  AND NOT EXISTS (
    SELECT 1 FROM parent_meetings pm
    WHERE pm.student_id = s.id
      AND pm.meeting_date = TIMESTAMPTZ '2026-12-15 15:00:00+04'
  );

-- 12) Şagird sənədləri: 200
INSERT INTO student_documents (
  student_id, document_type, document_number, issue_date, file_path
)
SELECT
  s.id,
  'şəxsiyyət vəsiqəsi',
  'DOC-' || lpad(s.id::text, 6, '0'),
  DATE '2020-01-01',
  '/uploads/students/' || s.id || '/doc.pdf'
FROM students s
WHERE s.id <= 200
  AND NOT EXISTS (
    SELECT 1 FROM student_documents d
    WHERE d.student_id = s.id
      AND d.document_type = 'şəxsiyyət vəsiqəsi'
  );

-- 13) Transferlər: 5
INSERT INTO student_transfers (
  student_id, from_class_id, to_class_id, transfer_date, reason, approved_by
)
SELECT
  s.id,
  s.class_id,
  ((s.class_id % 40) + 1),
  DATE '2026-11-20',
  'Nümunə transfer',
  (SELECT id FROM staff ORDER BY id LIMIT 1)
FROM students s
WHERE s.id <= 5
  AND NOT EXISTS (
    SELECT 1 FROM student_transfers st
    WHERE st.student_id = s.id
      AND st.transfer_date = DATE '2026-11-20'
  );

-- 14) Ödəniş növləri və şagird ödənişləri
INSERT INTO fee_types (name, code, amount) VALUES
  ('Aylıq təhsil haqqı', 'TUITION', 2500),
  ('Nahar', 'MEAL', 90),
  ('Nəqliyyat', 'TRANSPORT', 60)
ON CONFLICT (name) DO NOTHING;

INSERT INTO student_fees (
  student_id, fee_type_id, academic_year_id, amount_due,
  discount, amount_paid, due_date, status
)
SELECT
  s.id,
  (SELECT id FROM fee_types WHERE code = 'TUITION'),
  (SELECT id FROM academic_years WHERE is_active),
  2500,
  0,
  0,
  DATE '2026-09-30',
  'pending'
FROM students s
ON CONFLICT (student_id, fee_type_id, academic_year_id) DO NOTHING;

-- 15) Ödənişlər: ilk 500 şagird = 500 ödəniş, hər biri 500 AZN
INSERT INTO payments (
  student_fee_id, amount, payment_date, method,
  receipt_no, note, created_by
)
SELECT
  sf.id,
  500,
  DATE '2026-10-05',
  'cash',
  'PAY-2026-' || lpad(sf.id::text, 5, '0'),
  'İlkin ödəniş',
  (SELECT id FROM users WHERE username = 'admin')
FROM student_fees sf
WHERE sf.id <= 500
ON CONFLICT (receipt_no) DO NOTHING;

-- 16) Xərclər: 20
INSERT INTO expenses (category, description, amount, expense_date, vendor, invoice_no, created_by)
SELECT
  'kommunal',
  'Kommunal xərclər ' || g,
  100 + g * 10,
  DATE '2026-11-01' + (g % 20)::int,
  'Nümunə təchizatçı',
  'EXP-' || lpad(g::text, 4, '0'),
  (SELECT id FROM users WHERE username = 'admin')
FROM generate_series(1, 20) AS g
WHERE NOT EXISTS (
  SELECT 1 FROM expenses e WHERE e.invoice_no = 'EXP-' || lpad(g::text, 4, '0')
);

-- 17) Kitabxana: 100 kitab və 100 ixrac
INSERT INTO books (
  title, author, isbn, publisher, publication_year,
  category, total_copies, available_copies, shelf_location
)
SELECT
  'Kitab ' || g,
  'Müəllif ' || g,
  'ISBN-' || lpad(g::text, 5, '0'),
  'Nəşriyyat',
  2010 + (g % 16),
  'dərslik',
  1,
  1,
  'Rəf ' || (1 + (g % 10))
FROM generate_series(1, 100) AS g
ON CONFLICT (isbn) DO NOTHING;

INSERT INTO book_loans (book_id, student_id, due_date, status)
SELECT
  b.id,
  s.id,
  DATE '2026-12-01',
  'active'
FROM books b
JOIN students s ON s.id = b.id
WHERE b.id <= 100
  AND NOT EXISTS (
    SELECT 1 FROM book_loans bl WHERE bl.book_id = b.id AND bl.student_id = s.id
  );

-- 18) Nəqliyyat
INSERT INTO vehicles (plate_number, model, capacity, driver_name, driver_phone) VALUES
  ('10-AA-001', 'Otobüs 1', 30, 'Sürücü 1', '050-300-01-01'),
  ('10-AA-002', 'Otobüs 2', 30, 'Sürücü 2', '050-300-01-02'),
  ('10-AA-003', 'Otobüs 3', 30, 'Sürücü 3', '050-300-01-03'),
  ('10-AA-004', 'Otobüs 4', 30, 'Sürücü 4', '050-300-01-04')
ON CONFLICT (plate_number) DO NOTHING;

INSERT INTO routes (name, description, vehicle_id, start_point, end_point)
SELECT
  'Marşrut ' || g,
  'Məktəbə gedən marşrut',
  ((g - 1) % 4) + 1,
  'Başlanğıc ' || g,
  'Məktəb'
FROM generate_series(1, 8) AS g
ON CONFLICT (name) DO NOTHING;

INSERT INTO route_stops (route_id, stop_name, stop_order, pickup_time, dropoff_time)
SELECT
  r.id,
  'Dayanacaq ' || s,
  s,
  TIME '07:00' + (s * 15) * INTERVAL '1 minute',
  TIME '16:30' + (s * 10) * INTERVAL '1 minute'
FROM routes r
CROSS JOIN generate_series(1, 4) AS s
ON CONFLICT (route_id, stop_order) DO NOTHING;

INSERT INTO student_transport (student_id, route_id, stop_id, direction, start_date, is_active)
SELECT
  s.id,
  ((s.id - 1) % 8) + 1,
  (((s.id - 1) % 8) * 4) + ((s.id - 1) % 4) + 1,
  'both',
  DATE '2026-09-15',
  true
FROM students s
WHERE s.id <= 300
ON CONFLICT (student_id, route_id, direction) DO NOTHING;

-- 19) Yemək planları
INSERT INTO meal_plans (name, price_per_day, description) VALUES
  ('Standart', 5.00, 'Günorta yeməyi'),
  ('Vegetarian', 6.00, 'Tərəvəz yeməyi'),
  ('Premium', 8.00, 'İki yemək')
ON CONFLICT (name) DO NOTHING;

INSERT INTO student_meals (student_id, meal_plan_id, academic_year_id, start_date, is_active)
SELECT
  s.id,
  (SELECT id FROM meal_plans WHERE name = 'Standart'),
  (SELECT id FROM academic_years WHERE is_active),
  DATE '2026-09-15',
  true
FROM students s
WHERE s.id <= 300
ON CONFLICT (student_id, meal_plan_id, academic_year_id) DO NOTHING;

-- 20) Elanlar, tədbirlər, klublar
INSERT INTO announcements (title, body, audience, is_published, created_by)
SELECT
  'Elan ' || g,
  'Məktəb elanı ' || g,
  'all',
  true,
  (SELECT id FROM users WHERE username = 'admin')
FROM generate_series(1, 10) AS g
WHERE NOT EXISTS (SELECT 1 FROM announcements a WHERE a.title = 'Elan ' || g);

INSERT INTO events (title, description, event_start, event_end, location, audience, created_by)
SELECT
  'Tədbir ' || g,
  'Məktəb tədbiri ' || g,
  TIMESTAMPTZ '2027-01-15 10:00:00+04' + ((g - 1) * 7) * INTERVAL '1 day',
  TIMESTAMPTZ '2027-01-15 12:00:00+04' + ((g - 1) * 7) * INTERVAL '1 day',
  'Akt zalı',
  'all',
  (SELECT id FROM users WHERE username = 'admin')
FROM generate_series(1, 5) AS g
WHERE NOT EXISTS (SELECT 1 FROM events e WHERE e.title = 'Tədbir ' || g);

INSERT INTO event_participants (event_id, student_id, status)
SELECT
  ((s.id - 1) % 5) + 1,
  s.id,
  'registered'
FROM students s
WHERE s.id <= 50
  AND NOT EXISTS (
    SELECT 1 FROM event_participants ep
    WHERE ep.event_id = ((s.id - 1) % 5) + 1 AND ep.student_id = s.id
  );

INSERT INTO clubs (name, description, teacher_id, meeting_day, meeting_time, capacity)
SELECT
  'Klub ' || g,
  'Məktəb klubu ' || g,
  g,
  ((g - 1) % 5) + 1,
  TIME '14:30',
  20
FROM generate_series(1, 10) AS g
ON CONFLICT (name) DO NOTHING;

INSERT INTO club_members (club_id, student_id, joined_at)
SELECT
  ((s.id - 1) % 10) + 1,
  s.id,
  DATE '2026-10-01'
FROM students s
WHERE s.id <= 100
  AND NOT EXISTS (
    SELECT 1 FROM club_members cm
    WHERE cm.club_id = ((s.id - 1) % 10) + 1 AND cm.student_id = s.id
  );

-- 21) Bildirişlər və əlavələr
INSERT INTO notifications (user_id, title, message, channel)
SELECT
  ((g - 1) % 70) + 1,
  'Bildiriş ' || g,
  'Sistem bildirişi ' || g,
  'app'
FROM generate_series(1, 100) AS g
WHERE NOT EXISTS (
  SELECT 1 FROM notifications n WHERE n.user_id = ((g - 1) % 70) + 1 AND n.title = 'Bildiriş ' || g
);

INSERT INTO attachments (table_name, record_id, file_name, file_path, mime_type, uploaded_by)
SELECT
  'students',
  g,
  'sened-' || g || '.pdf',
  '/uploads/students/' || g || '/sened.pdf',
  'application/pdf',
  (SELECT id FROM users WHERE username = 'admin')
FROM generate_series(1, 20) AS g
WHERE NOT EXISTS (
  SELECT 1 FROM attachments a
  WHERE a.table_name = 'students' AND a.record_id = g AND a.file_name = 'sened-' || g || '.pdf'
);

-- Yoxlama
SELECT
  (SELECT count(*) FROM attendance) AS attendance,
  (SELECT count(*) FROM assessments) AS assessments,
  (SELECT count(*) FROM grades) AS grades,
  (SELECT count(*) FROM exam_schedules) AS exam_schedules,
  (SELECT count(*) FROM exam_results) AS exam_results,
  (SELECT count(*) FROM homework) AS homework,
  (SELECT count(*) FROM homework_submissions) AS homework_submissions,
  (SELECT count(*) FROM lesson_plans) AS lesson_plans,
  (SELECT count(*) FROM student_notes) AS student_notes,
  (SELECT count(*) FROM behavior_incidents) AS behavior_incidents,
  (SELECT count(*) FROM parent_meetings) AS parent_meetings,
  (SELECT count(*) FROM student_documents) AS student_documents,
  (SELECT count(*) FROM student_transfers) AS student_transfers,
  (SELECT count(*) FROM student_fees) AS student_fees,
  (SELECT count(*) FROM payments) AS payments,
  (SELECT count(*) FROM expenses) AS expenses,
  (SELECT count(*) FROM books) AS books,
  (SELECT count(*) FROM book_loans) AS book_loans,
  (SELECT count(*) FROM vehicles) AS vehicles,
  (SELECT count(*) FROM routes) AS routes,
  (SELECT count(*) FROM route_stops) AS route_stops,
  (SELECT count(*) FROM student_transport) AS student_transport,
  (SELECT count(*) FROM meal_plans) AS meal_plans,
  (SELECT count(*) FROM student_meals) AS student_meals,
  (SELECT count(*) FROM announcements) AS announcements,
  (SELECT count(*) FROM events) AS events,
  (SELECT count(*) FROM event_participants) AS event_participants,
  (SELECT count(*) FROM clubs) AS clubs,
  (SELECT count(*) FROM club_members) AS club_members,
  (SELECT count(*) FROM notifications) AS notifications,
  (SELECT count(*) FROM attachments) AS attachments;
