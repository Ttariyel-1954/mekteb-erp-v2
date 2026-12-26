import { Pencil, School, Trash2, UserRound, UserPlus } from "lucide-react";
import type { Classroom } from "../types";
import { PageHead } from "../ui";

export default function Classes({
  classes,
  onAdd,
  onEdit,
  onDelete,
  onViewStudents,
}: {
  classes: Classroom[];
  onAdd: () => void;
  onEdit: (c: Classroom) => void;
  onDelete: (c: Classroom) => void;
  onViewStudents: (name: string) => void;
}) {
  return (
    <div className="page">
      <PageHead
        title="Siniflər"
        subtitle="Sinif şöbələri, tutum və sinif müəllimləri bir yerdə."
        actions={<button className="btn primary" type="button" onClick={onAdd}><UserPlus size={16} /> Yeni sinif</button>}
      />
      <div className="class-grid">
        {classes.map((c) => {
          const pct = Math.min(100, Math.round((c.students / c.capacity) * 100));
          return (
            <article className="panel class-card" key={c.id}>
              <div className="class-top">
                <span className="class-number">{c.name}</span>
                <div className="entity-actions">
                  <button className="icon-btn small" type="button" onClick={() => onEdit(c)} aria-label={`${c.name} redaktə et`} title="Redaktə"><Pencil size={15} /></button>
                  <button className="icon-btn small danger-hover" type="button" onClick={() => onDelete(c)} aria-label={`${c.name} sil`} title="Sil"><Trash2 size={15} /></button>
                </div>
              </div>
              <div className="class-homeroom"><UserRound size={15} /> {c.homeroom || "Sinif müəllimi yoxdur"}</div>
              <div className="class-info"><span><School size={14} /> {c.floor}-ci mərtəbə</span><span>{c.students} / {c.capacity} şagird</span></div>
              <div className="capacity"><span><i style={{ width: `${pct}%` }} /></span><small>{pct}% dolu</small></div>
              <button className="text-link class-more" type="button" onClick={() => onViewStudents(c.name)}>Şagirdlərə bax <span>→</span></button>
            </article>
          );
        })}
      </div>
    </div>
  );
}
