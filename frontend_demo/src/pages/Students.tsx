import { useEffect, useMemo, useState } from "react";
import { ChevronLeft, ChevronRight, Download, Eye, Pencil, Search, SlidersHorizontal, Trash2, UserPlus } from "lucide-react";
import { STATUS_LABELS } from "../data";
import type { Classroom, Student } from "../types";
import { Avatar, EmptyState, Modal, PageHead } from "../ui";

interface Props {
  students: Student[];
  classes: Classroom[];
  query: string;
  classPreset?: string;
  onQueryChange: (value: string) => void;
  onAdd: () => void;
  onEdit: (student: Student) => void;
  onDelete: (student: Student) => void;
  onExport: () => void;
}

const PAGE_SIZE = 8;

export default function Students({ students, classes, query, classPreset, onQueryChange, onAdd, onEdit, onDelete, onExport }: Props) {
  const [classFilter, setClassFilter] = useState(classPreset ?? "all");
  const [statusFilter, setStatusFilter] = useState("all");
  const [page, setPage] = useState(1);
  const [viewing, setViewing] = useState<Student | null>(null);

  const filtered = useMemo(() => {
    const q = query.trim().toLocaleLowerCase("az");
    return students.filter((s) => {
      const haystack = `${s.firstName} ${s.lastName} ${s.id} ${s.email}`.toLocaleLowerCase("az");
      return (
        (!q || haystack.includes(q)) &&
        (classFilter === "all" || s.className === classFilter) &&
        (statusFilter === "all" || s.status === statusFilter)
      );
    });
  }, [students, query, classFilter, statusFilter]);

  useEffect(() => setPage(1), [query, classFilter, statusFilter]);

  const pages = Math.max(1, Math.ceil(filtered.length / PAGE_SIZE));
  const safePage = Math.min(page, pages);
  const visible = filtered.slice((safePage - 1) * PAGE_SIZE, safePage * PAGE_SIZE);

  useEffect(() => {
    if (!viewing) return;
    const close = (e: KeyboardEvent) => e.key === "Escape" && setViewing(null);
    document.addEventListener("keydown", close);
    return () => document.removeEventListener("keydown", close);
  }, [viewing]);

  function clearFilters() {
    onQueryChange("");
    setClassFilter("all");
    setStatusFilter("all");
  }

  return (
    <div className="page">
      <PageHead
        title="Şagirdlər"
        subtitle="Qeydiyyat, sinif və status üzrə bütün şagirdləri idarə edin."
        actions={
          <>
            <button className="btn ghost" type="button" onClick={onExport}><Download size={16} /> CSV ixrac et</button>
            <button className="btn primary" type="button" onClick={onAdd}><UserPlus size={16} /> Yeni şagird</button>
          </>
        }
      />

      <section className="panel toolbar-panel">
        <div className="toolbar">
          <label className="search-field toolbar-search">
            <Search size={17} />
            <span className="sr-only">Şagird axtarışı</span>
            <input value={query} onChange={(e) => onQueryChange(e.target.value)} placeholder="Ad, soyad, ID və ya e-poçt…" />
            {query && <button type="button" onClick={() => onQueryChange("")} className="field-clear" aria-label="Axtarışı təmizlə">×</button>}
          </label>
          <label className="filter-field">
            <span>Sinif</span>
            <select value={classFilter} onChange={(e) => setClassFilter(e.target.value)}>
              <option value="all">Bütün siniflər</option>
              {classes.map((c) => <option key={c.id} value={c.name}>{c.name}</option>)}
            </select>
          </label>
          <label className="filter-field">
            <span>Status</span>
            <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
              <option value="all">Bütün statuslar</option>
              {Object.entries(STATUS_LABELS).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
            </select>
          </label>
          <button className="btn ghost btn-icon-only" type="button" onClick={clearFilters} title="Filtrləri sıfırla" aria-label="Filtrləri sıfırla">
            <SlidersHorizontal size={16} />
          </button>
        </div>
        <p className="toolbar-count"><b>{filtered.length}</b> nəticə · göstərilir {visible.length} / {students.length}</p>
      </section>

      <section className="panel table-panel">
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Şagird</th><th>Sinif</th><th>Status</th><th>Davamiyyət</th><th>Orta bal</th><th className="align-right">Əməliyyatlar</th>
              </tr>
            </thead>
            <tbody>
              {visible.map((s) => (
                <tr key={s.id}>
                  <td>
                    <div className="person-cell">
                      <Avatar name={`${s.firstName} ${s.lastName}`} size="sm" tone={s.status === "active" ? "mint" : "gold"} />
                      <span><strong>{s.firstName} {s.lastName}</strong><small>{s.id} · {s.email}</small></span>
                    </div>
                  </td>
                  <td><span className="class-tag">{s.className}</span></td>
                  <td><span className={`status-chip ${s.status}`}><i />{STATUS_LABELS[s.status]}</span></td>
                  <td>
                    <div className="progress-cell"><span>{s.attendance}%</span><div><i style={{ width: `${s.attendance}%` }} /></div></div>
                  </td>
                  <td><strong className="table-score">{s.average.toFixed(1)}</strong><span className="table-score-max"> / 5</span></td>
                  <td>
                    <div className="row-actions">
                      <button className="icon-btn small" type="button" onClick={() => setViewing(s)} aria-label={`${s.firstName} haqqında bax`} title="Bax"><Eye size={16} /></button>
                      <button className="icon-btn small" type="button" onClick={() => onEdit(s)} aria-label={`${s.firstName} redaktə et`} title="Redaktə"><Pencil size={16} /></button>
                      <button className="icon-btn small danger-hover" type="button" onClick={() => onDelete(s)} aria-label={`${s.firstName} sil`} title="Sil"><Trash2 size={16} /></button>
                    </div>
                  </td>
                </tr>
              ))}
              {visible.length === 0 && (
                <tr><td colSpan={6}><EmptyState title="Şagird tapılmadı" text="Axtarış sözünü dəyişin və ya filtrləri sıfırlayın." /></td></tr>
              )}
            </tbody>
          </table>
        </div>
        <footer className="table-foot">
          <span>{filtered.length} nəticə</span>
          <div className="pager">
            <button className="icon-btn small" type="button" onClick={() => setPage((p) => Math.max(1, p - 1))} disabled={safePage === 1} aria-label="Əvvəlki səhifə"><ChevronLeft size={16} /></button>
            <span><b>{safePage}</b> / {pages}</span>
            <button className="icon-btn small" type="button" onClick={() => setPage((p) => Math.min(pages, p + 1))} disabled={safePage === pages} aria-label="Sonrakı səhifə"><ChevronRight size={16} /></button>
          </div>
        </footer>
      </section>

      {viewing && (
        <Modal
          eyebrow="Şagird kartı"
          title={`${viewing.firstName} ${viewing.lastName}`}
          onClose={() => setViewing(null)}
          width="md"
          footer={
            <>
              <button className="btn ghost" type="button" onClick={() => setViewing(null)}>Bağla</button>
              <button className="btn primary" type="button" onClick={() => { onEdit(viewing); setViewing(null); }}><Pencil size={15} /> Redaktə et</button>
            </>
          }
        >
          <div className="student-profile">
            <div className="student-profile-top">
              <Avatar name={`${viewing.firstName} ${viewing.lastName}`} size="lg" tone="mint" />
              <div>
                <span className={`status-chip ${viewing.status}`}><i />{STATUS_LABELS[viewing.status]}</span>
                <p>{viewing.className} sinfi · {viewing.id}</p>
              </div>
            </div>
            <div className="profile-stats">
              <div><span>Davamiyyət</span><b>{viewing.attendance}%</b></div>
              <div><span>Orta bal</span><b>{viewing.average.toFixed(1)}</b></div>
              <div><span>Sinif</span><b>{viewing.className}</b></div>
            </div>
            <dl className="profile-details">
              <div><dt>E-poçt</dt><dd>{viewing.email || "—"}</dd></div>
              <div><dt>Telefon</dt><dd>{viewing.phone || "—"}</dd></div>
              <div><dt>Valideyn</dt><dd>{viewing.guardian || "—"}</dd></div>
            </dl>
          </div>
        </Modal>
      )}
    </div>
  );
}
