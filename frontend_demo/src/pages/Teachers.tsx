import { useMemo, useState } from "react";
import { BookOpen, Mail, Pencil, Search, Trash2, UserPlus, UsersRound } from "lucide-react";
import type { Teacher } from "../types";
import { Avatar, EmptyState, PageHead } from "../ui";

export default function Teachers({
  teachers,
  onAdd,
  onEdit,
  onDelete,
}: {
  teachers: Teacher[];
  onAdd: () => void;
  onEdit: (t: Teacher) => void;
  onDelete: (t: Teacher) => void;
}) {
  const [q, setQ] = useState("");
  const filtered = useMemo(() => {
    const needle = q.trim().toLocaleLowerCase("az");
    if (!needle) return teachers;
    return teachers.filter((t) => `${t.fullName} ${t.subject} ${t.department}`.toLocaleLowerCase("az").includes(needle));
  }, [teachers, q]);

  return (
    <div className="page">
      <PageHead
        title="Müəllimlər"
        subtitle="Müəllim heyəti, fənlər və şöbələr üzrə tam siyahı."
        actions={<button className="btn primary" type="button" onClick={onAdd}><UserPlus size={16} /> Yeni müəllim</button>}
      />
      <section className="panel toolbar-panel">
        <label className="search-field toolbar-search">
          <Search size={17} />
          <span className="sr-only">Müəllim axtarışı</span>
          <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Ad, fənn və ya şöbə axtar…" />
        </label>
        <p className="toolbar-count"><UsersRound size={14} /> <b>{filtered.length}</b> müəllim</p>
      </section>

      {filtered.length === 0 ? (
        <section className="panel"><EmptyState title="Müəllim tapılmadı" text="Axtarışı dəyişin." /></section>
      ) : (
        <div className="entity-grid">
          {filtered.map((t) => (
            <article className="panel entity-card" key={t.id}>
              <div className="entity-card-top">
                <Avatar name={t.fullName} size="lg" tone="violet" />
                <div className="entity-actions">
                  <button className="icon-btn small" type="button" onClick={() => onEdit(t)} aria-label={`${t.fullName} redaktə et`} title="Redaktə"><Pencil size={15} /></button>
                  <button className="icon-btn small danger-hover" type="button" onClick={() => onDelete(t)} aria-label={`${t.fullName} sil`} title="Sil"><Trash2 size={15} /></button>
                </div>
              </div>
              <h3>{t.fullName}</h3>
              <p className="entity-role">{t.subject} müəllimi</p>
              <div className="entity-meta">
                <span><BookOpen size={14} /> {t.department}</span>
                <span><Mail size={14} /> {t.email || "—"}</span>
              </div>
              <div className="entity-foot">
                <span><b>{t.experience}</b> il təcrübə</span>
                <span className="chip-soft">{t.subject}</span>
              </div>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
