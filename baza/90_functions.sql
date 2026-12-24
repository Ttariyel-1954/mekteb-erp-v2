\set ON_ERROR_STOP on

SET ROLE mekteb_owner;
SET search_path = mekteb, public;

-- 1. Aktiv tədris ilinin id-si
CREATE OR REPLACE FUNCTION fn_current_academic_year()
RETURNS bigint
LANGUAGE sql
STABLE
SET search_path = mekteb, public
AS $$
  SELECT id
  FROM academic_years
  WHERE is_active
  ORDER BY start_date DESC
  LIMIT 1;
$$;

-- 2. Şagirdin yarımillik ortalaması
CREATE OR REPLACE FUNCTION fn_student_average(p_student_id bigint, p_term_id bigint)
RETURNS numeric
LANGUAGE sql
STABLE
SET search_path = mekteb, public
AS $$
  SELECT round(avg(score), 2)
  FROM grades
  WHERE student_id = p_student_id
    AND term_id = p_term_id
    AND score IS NOT NULL;
$$;

-- 3. Şagirdin davamiyyət faizi
CREATE OR REPLACE FUNCTION fn_attendance_rate(p_student_id bigint, p_term_id bigint)
RETURNS numeric
LANGUAGE sql
STABLE
SET search_path = mekteb, public
AS $$
  SELECT round(
    100.0 * count(*) FILTER (WHERE a.status IN ('present','excused')) /
    NULLIF(count(*), 0), 2
  )
  FROM attendance a
  JOIN terms t ON t.id = p_term_id
  WHERE a.student_id = p_student_id
    AND a.attendance_date BETWEEN t.start_date AND t.end_date;
$$;

-- 4. Müəllimin həftəlik yükü
CREATE OR REPLACE FUNCTION fn_teacher_weekly_hours(p_teacher_id bigint)
RETURNS integer
LANGUAGE sql
STABLE
SET search_path = mekteb, public
AS $$
  SELECT COALESCE(sum(weekly_hours), 0)::integer
  FROM class_subjects
  WHERE teacher_id = p_teacher_id
    AND is_active;
$$;

-- 5. Şagirdin ümumi ödəniş balansı
CREATE OR REPLACE FUNCTION fn_fee_balance(p_student_id bigint)
RETURNS numeric
LANGUAGE sql
STABLE
SET search_path = mekteb, public
AS $$
  SELECT COALESCE(sum(amount_due - discount - amount_paid), 0)
  FROM student_fees
  WHERE student_id = p_student_id
    AND status <> 'cancelled';
$$;

-- 6. Şagird axtarışı
CREATE OR REPLACE FUNCTION fn_search_student(p_text text)
RETURNS TABLE(id bigint, full_name text, class_name text, status text)
LANGUAGE plpgsql
STABLE
SET search_path = mekteb, public
AS $$
BEGIN
  RETURN QUERY
  SELECT
    s.id,
    s.last_name || ' ' || s.first_name,
    c.name,
    s.status
  FROM students s
  LEFT JOIN classes c ON c.id = s.class_id
  WHERE s.last_name ILIKE '%' || coalesce(p_text, '') || '%'
     OR s.first_name ILIKE '%' || coalesce(p_text, '') || '%'
     OR s.national_id ILIKE '%' || coalesce(p_text, '') || '%'
  ORDER BY s.last_name, s.first_name
  LIMIT 50;
END;
$$;

-- 7. updated_at sahəsini avtomatik yeniləyən trigger funksiyası
CREATE OR REPLACE FUNCTION fn_touch_updated_at()
RETURNS trigger
LANGUAGE plpgsql
SET search_path = mekteb, public
AS $$
BEGIN
  NEW.updated_at := now();
  RETURN NEW;
END;
$$;

-- 8. Sinifdə eyni gün/saatda iki dərs olmasın
CREATE OR REPLACE FUNCTION fn_timetable_class_conflict()
RETURNS trigger
LANGUAGE plpgsql
SET search_path = mekteb, public
AS $$
BEGIN
  IF EXISTS (
    SELECT 1
    FROM timetable_entries t
    WHERE t.academic_year_id = NEW.academic_year_id
      AND t.class_id = NEW.class_id
      AND t.day_of_week = NEW.day_of_week
      AND t.period_no = NEW.period_no
      AND t.id <> COALESCE(NEW.id, 0)
  ) THEN
    RAISE EXCEPTION 'Sinif % gün % saat % üçün artıq dərs var',
      NEW.class_id, NEW.day_of_week, NEW.period_no
      USING ERRCODE = '23505';
  END IF;
  RETURN NEW;
END;
$$;

-- 9. Müəllimdə eyni gün/saatda iki dərs olmasın
CREATE OR REPLACE FUNCTION fn_timetable_teacher_conflict()
RETURNS trigger
LANGUAGE plpgsql
SET search_path = mekteb, public
AS $$
BEGIN
  IF EXISTS (
    SELECT 1
    FROM timetable_entries t
    WHERE t.academic_year_id = NEW.academic_year_id
      AND t.teacher_id = NEW.teacher_id
      AND t.day_of_week = NEW.day_of_week
      AND t.period_no = NEW.period_no
      AND t.id <> COALESCE(NEW.id, 0)
  ) THEN
    RAISE EXCEPTION 'Müəllim % gün % saat % üçün artıq dərsdədir',
      NEW.teacher_id, NEW.day_of_week, NEW.period_no
      USING ERRCODE = '23505';
  END IF;
  RETURN NEW;
END;
$$;

-- 10. Otaqda eyni gün/saatda iki dərs olmasın
CREATE OR REPLACE FUNCTION fn_timetable_room_conflict()
RETURNS trigger
LANGUAGE plpgsql
SET search_path = mekteb, public
AS $$
BEGIN
  IF NEW.room_id IS NOT NULL AND EXISTS (
    SELECT 1
    FROM timetable_entries t
    WHERE t.academic_year_id = NEW.academic_year_id
      AND t.room_id = NEW.room_id
      AND t.day_of_week = NEW.day_of_week
      AND t.period_no = NEW.period_no
      AND t.id <> COALESCE(NEW.id, 0)
  ) THEN
    RAISE EXCEPTION 'Otaq % gün % saat % üçün artıq məşğuldur',
      NEW.room_id, NEW.day_of_week, NEW.period_no
      USING ERRCODE = '23505';
  END IF;
  RETURN NEW;
END;
$$;

-- 11. Ödəniş əlavə/redaktə/silinəndə student_fees cədvəlini yenilə
CREATE OR REPLACE FUNCTION fn_apply_payment()
RETURNS trigger
LANGUAGE plpgsql
SET search_path = mekteb, public
AS $$
DECLARE
  v_fee_id bigint;
BEGIN
  IF TG_OP = 'DELETE' THEN
    v_fee_id := OLD.student_fee_id;
  ELSE
    v_fee_id := NEW.student_fee_id;
  END IF;

  UPDATE student_fees sf
  SET
    amount_paid = COALESCE((
      SELECT sum(p.amount)
      FROM payments p
      WHERE p.student_fee_id = sf.id
    ), 0),
    status = CASE
      WHEN sf.amount_due - sf.discount <= 0 THEN 'paid'
      WHEN COALESCE((SELECT sum(p.amount) FROM payments p WHERE p.student_fee_id = sf.id), 0)
           >= sf.amount_due - sf.discount THEN 'paid'
      WHEN COALESCE((SELECT sum(p.amount) FROM payments p WHERE p.student_fee_id = sf.id), 0) > 0 THEN 'partial'
      WHEN sf.due_date IS NOT NULL AND sf.due_date < CURRENT_DATE THEN 'overdue'
      ELSE 'pending'
    END,
    updated_at = now()
  WHERE sf.id = v_fee_id;

  RETURN NULL;
END;
$$;

-- 12. Şagird əlavə/redaktə/silinəndə audit jurnalına yaz
CREATE OR REPLACE FUNCTION fn_audit_student()
RETURNS trigger
LANGUAGE plpgsql
SET search_path = mekteb, public
AS $$
DECLARE
  v_id bigint;
BEGIN
  IF TG_OP = 'DELETE' THEN
    v_id := OLD.id;
  ELSE
    v_id := NEW.id;
  END IF;

  INSERT INTO audit_log (action, table_name, record_id, old_data, new_data)
  VALUES (
    TG_OP,
    'students',
    v_id,
    CASE WHEN TG_OP IN ('UPDATE','DELETE') THEN to_jsonb(OLD) ELSE NULL END,
    CASE WHEN TG_OP IN ('INSERT','UPDATE') THEN to_jsonb(NEW) ELSE NULL END
  );
  RETURN NULL;
END;
$$;

-- Yoxlama: mekteb sxemində 12 funksiya olmalıdır.
SELECT count(*) AS function_count
FROM information_schema.routines
WHERE routine_schema = 'mekteb' AND routine_type = 'FUNCTION';
