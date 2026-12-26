import {
  ArrowUpRight,
  CalendarPlus,
  CalendarDays,
  ChartColumn,
  Clock,
  Download,
  GraduationCap,
  Plus,
  School,
  Sparkles,
  TrendingUp,
  UserPlus,
  UsersRound,
} from "lucide-react";
import { ATTENDANCE, PERIOD_TIMES, WEEK_SHORT } from "../data";
import type { Lesson, PageId, Student } from "../types";
import { Avatar } from "../ui";

const AZ_MONTHS = ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avqust", "sentyabr", "oktyabr", "noyabr", "dekabr"];
const AZ_WEEKDAYS = ["bazar", "bazar ertəsi", "çərşənbə axşamı", "çərşənbə", "cümə axşamı", "cümə", "şənbə"];

interface Props {
  counts: { students: number; teachers: number; classes: number; lessons: number };
  students: Student[];
  lessons: Lesson[];
  onNewStudent: () => void;
  onNewLesson: () => void;
  onReport: () => void;
  go: (page: PageId) => void;
}

function Kpi({
  label, value, note, icon, tone, trend,
}: {
  label: string; value: number | string; note: string; icon: React.ReactNode; tone: string; trend?: string;
}) {
  return (
    <article className={`kpi-card tone-${tone}`}>
      <div className="kpi-top">
        <span className="kpi-icon">{icon}</span>
        {trend && <span className="trend"><TrendingUp size={13} /> {trend}</span>}
      </div>
      <p className="kpi-label">{label}</p>
      <p className="kpi-value">{value.toLocaleString("az-AZ")}</p>
      <p className="kpi-note">{note}</p>
    </article>
  );
}

export default function Dashboard({ counts, students, lessons, onNewStudent, onNewLesson, onReport, go }: Props) {
  const todayIndex = (new Date().getDay() + 6) % 7;
  const todayName = todayIndex < 5 ? WEEK_SHORT[todayIndex] : null;
  const todayLessons = todayIndex < 5 ? lessons.filter((l) => l.day === todayIndex).slice(0, 4) : [];
  const avgAttendance = students.length
    ? Math.round(students.reduce((sum, s) => sum + s.attendance, 0) / students.length)
    : 0;
  const recent = [...students].slice(-4).reverse();
  const now = new Date();
  const dateLabel = `${now.getDate()} ${AZ_MONTHS[now.getMonth()]}, ${AZ_WEEKDAYS[now.getDay()]}`;

  return (
    <div className="page dashboard-page">
      <header className="page-head dashboard-greeting">
        <div>
          <p className="eyebrow"><Sparkles size={13} /> {dateLabel}</p>
          <h1>Xoş gəlmisiniz, <em>Aysel xanım.</em></h1>
          <p>Bu gün məktəbinizin nəbzi belədir. Qalan işlər bir kliklə sizin əlinizdədir.</p>
        </div>
        <div className="page-head-actions">
          <button className="btn ghost" type="button" onClick={onReport}><Download size={16} /> Hesabat</button>
          <button className="btn primary" type="button" onClick={onNewStudent}><UserPlus size={16} /> Yeni şagird</button>
        </div>
      </header>

      <section className="kpi-grid" aria-label="Əsas göstəricilər">
        <Kpi label="Aktiv şagirdlər" value={counts.students} note="Bütün şagird siyahısı" icon={<UsersRound size={19} />} tone="mint" trend="+2.4%" />
        <Kpi label="Müəllimlər" value={counts.teachers} note="Fənn müəllimləri" icon={<GraduationCap size={19} />} tone="blue" trend="+1" />
        <Kpi label="Siniflər" value={counts.classes} note="Aktiv sinif şöbələri" icon={<School size={19} />} tone="gold" />
        <Kpi label="Həftəlik dərs" value={counts.lessons} note="Cədvəldə olan yerləşmələr" icon={<CalendarDays size={19} />} tone="coral" trend="+3.1%" />
      </section>

      <div className="dashboard-columns">
        <div className="stack">
          <section className="panel attendance-panel">
            <div className="panel-head">
              <div>
                <p className="eyebrow">Analitika</p>
                <h2>Davamiyyət dinamikası</h2>
              </div>
              <span className="soft-badge"><ChartColumn size={14} /> Bu həftə</span>
            </div>
            <div className="attendance-summary">
              <div>
                <strong>{avgAttendance}%</strong>
                <span>ortalama davamiyyət</span>
              </div>
              <div className="attendance-legend">
                <span><i className="legend-dot" /> Cari həftə</span>
                <span><i className="legend-dot ghost" /> Hədəf 92%</span>
              </div>
            </div>
            <div className="bar-chart" role="img" aria-label="Həftənin günləri üzrə davamiyyət faizi">
              {ATTENDANCE.map((item) => (
                <div className="bar-col" key={item.day}>
                  <span className="bar-value">{item.value}%</span>
                  <div className="bar-track"><span className="bar-fill" style={{ height: `${item.value}%` }} /></div>
                  <span className="bar-label">{item.day}</span>
                </div>
              ))}
            </div>
          </section>

          <section className="panel recent-panel">
            <div className="panel-head">
              <div>
                <p className="eyebrow">Şagirdlər</p>
                <h2>Son əlavə olunanlar</h2>
              </div>
              <button className="text-link" type="button" onClick={() => go("students")}>Hamısına bax <ArrowUpRight size={14} /></button>
            </div>
            <div className="mini-student-list">
              {recent.map((s) => (
                <button className="mini-student" key={s.id} type="button" onClick={() => go("students")}>
                  <Avatar name={`${s.firstName} ${s.lastName}`} size="sm" tone={s.className === "7D" ? "mint" : "gold"} />
                  <span className="mini-student-copy">
                    <strong>{s.firstName} {s.lastName}</strong>
                    <small>{s.className} · {s.id}</small>
                  </span>
                  <span className="mini-student-value"><b>{s.average.toFixed(1)}</b><small>orta bal</small></span>
                </button>
              ))}
            </div>
          </section>
        </div>

        <aside className="stack">
          <section className="panel quick-panel">
            <div className="panel-head">
              <div>
                <p className="eyebrow">Qısa yol</p>
                <h2>Sürətli əməliyyatlar</h2>
              </div>
            </div>
            <div className="quick-actions">
              <button className="quick-action quick-mint" type="button" onClick={onNewStudent}>
                <span className="qa-icon"><UserPlus size={18} /></span><span><b>Yeni şagird</b><small>Qeydiyyatı aç</small></span><Plus size={15} />
              </button>
              <button className="quick-action quick-gold" type="button" onClick={onNewLesson}>
                <span className="qa-icon"><CalendarPlus size={18} /></span><span><b>Yeni dərs</b><small>Cədvələ əlavə et</small></span><Plus size={15} />
              </button>
              <button className="quick-action quick-blue" type="button" onClick={() => go("timetable")}>
                <span className="qa-icon"><CalendarDays size={18} /></span><span><b>Cədvəli aç</b><small>Həftəlik dərslər</small></span><ArrowUpRight size={15} />
              </button>
              <button className="quick-action quick-coral" type="button" onClick={onReport}>
                <span className="qa-icon"><Download size={18} /></span><span><b>Hesabat və CSV</b><small>Məlumatı ixrac et</small></span><ArrowUpRight size={15} />
              </button>
            </div>
          </section>

          <section className="panel today-panel">
            <div className="panel-head">
              <div>
                <p className="eyebrow">Cədvəl</p>
                <h2>{todayName ? `Bu gün · ${todayName}` : "Bu gün dərs yoxdur"}</h2>
              </div>
              <Clock size={18} className="muted-icon" />
            </div>
            {todayLessons.length > 0 ? (
              <div className="today-list">
                {todayLessons.map((lesson) => (
                  <div className="today-row" key={lesson.id}>
                    <span className="today-time">{PERIOD_TIMES[lesson.period - 1]}</span>
                    <span className="today-line" />
                    <span className="today-copy">
                      <strong>{lesson.subject}</strong>
                      <small>{lesson.className} · {lesson.room} otaq</small>
                    </span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="panel-help">Bu gün üçün planlaşdırılmış dərs yoxdur. Dərs əlavə etmək üçün cədvələ keçin.</p>
            )}
            <button className="text-link today-more" type="button" onClick={() => go("timetable")}>
              Dərs cədvəlinə keç <ArrowUpRight size={14} />
            </button>
          </section>
        </aside>
      </div>
    </div>
  );
}
