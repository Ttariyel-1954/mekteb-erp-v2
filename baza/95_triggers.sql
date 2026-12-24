\set ON_ERROR_STOP on

SET ROLE mekteb_owner;
SET search_path = mekteb, public;

DROP TRIGGER IF EXISTS trg_students_touch ON students;
CREATE TRIGGER trg_students_touch
BEFORE UPDATE ON students
FOR EACH ROW
EXECUTE FUNCTION fn_touch_updated_at();

DROP TRIGGER IF EXISTS trg_teachers_touch ON teachers;
CREATE TRIGGER trg_teachers_touch
BEFORE UPDATE ON teachers
FOR EACH ROW
EXECUTE FUNCTION fn_touch_updated_at();

DROP TRIGGER IF EXISTS trg_timetable_class_conflict ON timetable_entries;
CREATE TRIGGER trg_timetable_class_conflict
BEFORE INSERT OR UPDATE ON timetable_entries
FOR EACH ROW
EXECUTE FUNCTION fn_timetable_class_conflict();

DROP TRIGGER IF EXISTS trg_timetable_teacher_conflict ON timetable_entries;
CREATE TRIGGER trg_timetable_teacher_conflict
BEFORE INSERT OR UPDATE ON timetable_entries
FOR EACH ROW
EXECUTE FUNCTION fn_timetable_teacher_conflict();

DROP TRIGGER IF EXISTS trg_timetable_room_conflict ON timetable_entries;
CREATE TRIGGER trg_timetable_room_conflict
BEFORE INSERT OR UPDATE ON timetable_entries
FOR EACH ROW
EXECUTE FUNCTION fn_timetable_room_conflict();

DROP TRIGGER IF EXISTS trg_payments_apply ON payments;
CREATE TRIGGER trg_payments_apply
AFTER INSERT OR UPDATE OR DELETE ON payments
FOR EACH ROW
EXECUTE FUNCTION fn_apply_payment();

DROP TRIGGER IF EXISTS trg_students_audit ON students;
CREATE TRIGGER trg_students_audit
AFTER INSERT OR UPDATE OR DELETE ON students
FOR EACH ROW
EXECUTE FUNCTION fn_audit_student();

-- Yoxlama: 7 trg_ trimmeri olmalıdır.
SELECT count(*) AS explicit_triggers
FROM pg_trigger t
JOIN pg_class c ON c.oid = t.tgrelid
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE NOT t.tgisinternal
  AND n.nspname = 'mekteb'
  AND t.tgname LIKE 'trg_%';
