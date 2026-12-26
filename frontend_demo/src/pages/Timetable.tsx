import { useState } from "react";
import { CalendarDays, CalendarPlus, Pencil, Plus } from "lucide-react";
import { PERIODS, PERIOD_TIMES, WEEK_LONG, WEEK_SHORT } from "../data";
import type { Classroom, Lesson } from "../types";
import { PageHead } from "../ui";

export default function Timetable({
  lessons,
  classes,
  onAdd,
  onEdit,
}: {
  lessons: Lesson[];
  classes: Classroom[];
  onAdd: (preset: { className: string; day?: number; period?: number }) => void;
  onEdit: (lesson: Lesson) => void;
}) {
  const [className, setClassName] = useState("7D");
  const classLessons = lessons.filter((l) => l.className === className);
  const free = PERIODS.length * WEEK_SHORT.length - classLessons.length;

  return (
    <div className="page">
      <PageHead
        title="Dərs cədvəli"
        subtitle="Sinif üzrə həftəlik cədvəli idarə edin: əlavə et, redaktə et, boş xanaları doldur."
        actions={<button className="btn primary" type="button" onClick={() => onAdd({ className })}><CalendarPlus size={16} /> Yeni dərs</button>}
      />
      <section className="panel toolbar-panel">
        <div className="toolbar">
          <label className="filter-field">
            <span>Sinif</span>
            <select value={className} onChange={(e) => setClassName(e.target.value)}>
              {classes.map((c) => <option key={c.id} value={c.name}>{c.name}</option>)}
              {!classes.some((c) => c.name === className) && <option value={className}>{className}</option>}
            </select>
          </label>
          <span className="toolbar-vert-divider" />
          <span className="tt-summary"><CalendarDays size={15} /> <b>{classLessons.length}</b> dərs</span>
          <span className="tt-summary"><Plus size={15} /> <b>{free}</b> boş xana</span>
          <span className="tt-summary"><Pencil size={15} /> kliklə redaktə</span>
        </div>
      </section>

      <section className="panel tt-panel">
        <div className="table-wrap timetable-wrap">
          <table className="timetable">
            <thead>
              <tr>
                <th className="time-col">Saat</th>
                {WEEK_LONG.map((day, i) => (
                  <th key={day} title={day}><span className="tt-day-long">{day}</span><span className="tt-day-short">{WEEK_SHORT[i]}</span></th>
                ))}
              </tr>
            </thead>
            <tbody>
              {PERIODS.map((period) => (
                <tr key={period}>
                  <th className="time-col"><b>{period}</b><span>{PERIOD_TIMES[period - 1]}</span></th>
                  {WEEK_SHORT.map((_, day) => {
                    const lesson = classLessons.find((l) => l.day === day && l.period === period);
                    return (
                      <td key={day} className={lesson ? "tt-filled" : ""}>
                        {lesson ? (
                          <button className="tt-lesson" type="button" onClick={() => onEdit(lesson)} title="Redaktə et">
                            <strong>{lesson.subject}</strong>
                            <span>{lesson.teacher}</span>
                            <small>Otaq {lesson.room}</small>
                            <Pencil size={12} className="tt-pencil" />
                          </button>
                        ) : (
                          <button className="tt-empty" type="button" onClick={() => onAdd({ className, day, period })} aria-label={`${WEEK_LONG[day]}, ${period}-ci saat: dərs əlavə et`}>
                            <Plus size={17} />
                          </button>
                        )}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
      <p className="page-hint"><Plus size={13} /> Boş xanaya klikləyəndə həmin gün və saat üçün yeni dərs forması açılır. Dərsi klikləyəndə redaktə pəncərəsi açılır.</p>
    </div>
  );
}
