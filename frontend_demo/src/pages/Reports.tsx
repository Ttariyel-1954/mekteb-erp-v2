import { CalendarDays, Download, FileSpreadsheet, GraduationCap, UsersRound } from "lucide-react";
import type { Lesson, Student } from "../types";
import { PageHead } from "../ui";

export default function Reports({
  students,
  lessons,
  counts,
  onExportStudents,
  onExportTimetable,
}: {
  students: Student[];
  lessons: Lesson[];
  counts: { students: number; teachers: number; classes: number; lessons: number };
  onExportStudents: () => void;
  onExportTimetable: () => void;
}) {
  const active = students.filter((s) => s.status === "active").length;
  const avgAttendance = students.length ? Math.round(students.reduce((a, s) => a + s.attendance, 0) / students.length) : 0;
  const avgScore = students.length ? (students.reduce((a, s) => a + s.average, 0) / students.length).toFixed(1) : "0.0";
  const top = [...students].sort((a, b) => b.average - a.average).slice(0, 5);

  return (
    <div className="page">
      <PageHead
        title="Hesabatlar"
        subtitle="Məktəbin əsas göstəriciləri, ixrac və qısa icmal."
        actions={<button className="btn primary" type="button" onClick={onExportStudents}><Download size={16} /> Şagirdləri CSV ixrac et</button>}
      />
      <div className="report-grid">
        <article className="panel report-card"><span className="report-icon mint"><UsersRound size={20} /></span><p>Şagirdlər</p><strong>{counts.students.toLocaleString("az-AZ")}</strong><small>{active} aktiv demo qeyd</small></article>
        <article className="panel report-card"><span className="report-icon violet"><GraduationCap size={20} /></span><p>Müəllimlər</p><strong>{counts.teachers}</strong><small>Fənn müəllimləri</small></article>
        <article className="panel report-card"><span className="report-icon gold"><CalendarDays size={20} /></span><p>Həftəlik dərs</p><strong>{counts.lessons.toLocaleString("az-AZ")}</strong><small>{lessons.length} demo yerləşmə</small></article>
        <article className="panel report-card"><span className="report-icon coral"><FileSpreadsheet size={20} /></span><p>Orta davamiyyət</p><strong>{avgAttendance}%</strong><small>Orta bal: {avgScore}</small></article>
      </div>

      <div className="report-columns">
        <section className="panel">
          <div className="panel-head">
            <div><p className="eyebrow">İxrac</p><h2>Məlumat faylları</h2></div>
          </div>
          <div className="export-list">
            <div className="export-row">
              <span className="export-icon"><FileSpreadsheet size={19} /></span>
              <div><strong>Şagird siyahısı</strong><small>CSV · UTF-8 · bütün sahələr</small></div>
              <button className="btn ghost" type="button" onClick={onExportStudents}><Download size={15} /> Yüklə</button>
            </div>
            <div className="export-row">
              <span className="export-icon"><CalendarDays size={19} /></span>
              <div><strong>Həftəlik dərs cədvəli</strong><small>CSV · sinif, gün, saat, fənn</small></div>
              <button className="btn ghost" type="button" onClick={onExportTimetable}><Download size={15} /> Yüklə</button>
            </div>
          </div>
          <p className="panel-help">CSV faylları Excel və Google Sheets-də açılır. UTF-8 BOM Azərbaycan hərflərinin düzgün görünməsini təmin edir.</p>
        </section>
        <section className="panel">
          <div className="panel-head">
            <div><p className="eyebrow">Sıralama</p><h2>Ən yüksək orta bal</h2></div>
          </div>
          <div className="rank-list">
            {top.map((s, i) => (
              <div className="rank-row" key={s.id}>
                <span className={`rank-num rank-${i + 1}`}>{i + 1}</span>
                <span className="rank-name"><strong>{s.firstName} {s.lastName}</strong><small>{s.className} sinfi</small></span>
                <span className="rank-score">{s.average.toFixed(1)}</span>
              </div>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
