\set ON_ERROR_STOP on

SET ROLE mekteb_owner;
SET search_path = mekteb, public;

-- 28 əlavə indeks. Primary key və UNIQUE məhdudiyyətlərinin indeksləri
-- bunlara daxil deyil.

CREATE INDEX IF NOT EXISTS idx_students_class_id
  ON students (class_id);
CREATE INDEX IF NOT EXISTS idx_students_last_first
  ON students (last_name, first_name);
CREATE INDEX IF NOT EXISTS idx_students_status
  ON students (status);
CREATE INDEX IF NOT EXISTS idx_teachers_department_id
  ON teachers (department_id);
CREATE INDEX IF NOT EXISTS idx_teachers_last_first
  ON teachers (last_name, first_name);

CREATE INDEX IF NOT EXISTS idx_classes_academic_year_id
  ON classes (academic_year_id);
CREATE INDEX IF NOT EXISTS idx_classes_grade_level_id
  ON classes (grade_level_id);

CREATE INDEX IF NOT EXISTS idx_class_subjects_class_id
  ON class_subjects (class_id);
CREATE INDEX IF NOT EXISTS idx_class_subjects_teacher_id
  ON class_subjects (teacher_id);
CREATE INDEX IF NOT EXISTS idx_class_subjects_subject_id
  ON class_subjects (subject_id);

CREATE INDEX IF NOT EXISTS idx_timetable_class_day_period
  ON timetable_entries (class_id, day_of_week, period_no);
CREATE INDEX IF NOT EXISTS idx_timetable_teacher_day_period
  ON timetable_entries (teacher_id, day_of_week, period_no);
CREATE INDEX IF NOT EXISTS idx_timetable_room_day_period
  ON timetable_entries (room_id, day_of_week, period_no);

CREATE INDEX IF NOT EXISTS idx_attendance_student_date
  ON attendance (student_id, attendance_date);
CREATE INDEX IF NOT EXISTS idx_attendance_class_date
  ON attendance (class_id, attendance_date);

CREATE INDEX IF NOT EXISTS idx_grades_student_term
  ON grades (student_id, term_id);
CREATE INDEX IF NOT EXISTS idx_grades_class_subject_term
  ON grades (class_subject_id, term_id);
CREATE INDEX IF NOT EXISTS idx_assessments_class_subject_term
  ON assessments (class_subject_id, term_id);

CREATE INDEX IF NOT EXISTS idx_exam_schedules_term_date
  ON exam_schedules (term_id, exam_date);
CREATE INDEX IF NOT EXISTS idx_exam_results_exam_student
  ON exam_results (exam_schedule_id, student_id);

CREATE INDEX IF NOT EXISTS idx_homework_class_subject_due
  ON homework (class_subject_id, due_date);
CREATE INDEX IF NOT EXISTS idx_homework_submissions_homework_student
  ON homework_submissions (homework_id, student_id);

CREATE INDEX IF NOT EXISTS idx_student_guardians_student_id
  ON student_guardians (student_id);
CREATE INDEX IF NOT EXISTS idx_student_guardians_guardian_id
  ON student_guardians (guardian_id);

CREATE INDEX IF NOT EXISTS idx_student_fees_student_id
  ON student_fees (student_id);
CREATE INDEX IF NOT EXISTS idx_payments_fee_id
  ON payments (student_fee_id);
CREATE INDEX IF NOT EXISTS idx_book_loans_book_id
  ON book_loans (book_id);

CREATE INDEX IF NOT EXISTS idx_audit_log_created_at
  ON audit_log (created_at);

-- Yoxlama: idx_ ilə başlayan 28 indeks olmalıdır.
SELECT count(*) AS explicit_indexes
FROM pg_indexes
WHERE schemaname = 'mekteb' AND indexname LIKE 'idx_%';
