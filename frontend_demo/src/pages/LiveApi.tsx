import { useEffect, useState } from "react";
import {
  AlertTriangle,
  ArrowUpRight,
  CircleCheck,
  Database,
  LogIn,
  RefreshCw,
  Search,
  ShieldCheck,
} from "lucide-react";
import { ApiUnauthorizedError, apiGet } from "../api";
import { Avatar, PageHead } from "../ui";

interface LiveUser {
  id: number;
  username: string;
  full_name: string;
  role_code: string;
  permissions: string[];
}

interface LiveStats {
  students: number;
  teachers: number;
  classes: number;
  guardians: number;
  timetable: number;
}

interface LiveStudent {
  id: number;
  first_name: string;
  last_name: string;
  national_id: string | null;
  status: string;
  email: string | null;
  class_name: string | null;
}

interface StudentPage {
  items: LiveStudent[];
  total: number;
  page: number;
  per_page: number;
  pages: number;
}

type Phase = "loading" | "unauth" | "error" | "ok";

const STATUS_LABEL: Record<string, string> = {
  active: "Aktiv",
  inactive: "Deaktiv",
  graduated: "Məzun",
  transferred: "Transfer",
  expelled: "Xaric",
};

const PER_PAGE = 8;

function asErrorMessage(error: unknown): string {
  return error instanceof Error ? error.message : String(error);
}

export default function LiveApi() {
  const [phase, setPhase] = useState<Phase>("loading");
  const [user, setUser] = useState<LiveUser | null>(null);
  const [stats, setStats] = useState<LiveStats | null>(null);
  const [error, setError] = useState("");
  const [queryInput, setQueryInput] = useState("");
  const [appliedQuery, setAppliedQuery] = useState("");
  const [page, setPage] = useState(1);
  const [listing, setListing] = useState<StudentPage | null>(null);
  const [listLoading, setListLoading] = useState(false);
  const [listError, setListError] = useState("");
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    let alive = true;
    setPhase("loading");
    (async () => {
      try {
        const me = await apiGet<{ user: LiveUser }>("/api/v1/me");
        const statsData = await apiGet<{ stats: LiveStats }>("/api/v1/stats");
        if (!alive) return;
        setUser(me.user);
        setStats(statsData.stats);
        setPhase("ok");
      } catch (err) {
        if (!alive) return;
        if (err instanceof ApiUnauthorizedError) {
          setPhase("unauth");
        } else {
          setError(asErrorMessage(err));
          setPhase("error");
        }
      }
    })();
    return () => { alive = false; };
  }, [reloadKey]);

  useEffect(() => {
    if (phase !== "ok") return;
    let alive = true;
    setListLoading(true);
    setListError("");
    (async () => {
      try {
        const params = new URLSearchParams({
          q: appliedQuery,
          page: String(page),
          per_page: String(PER_PAGE),
        });
        const data = await apiGet<StudentPage>(`/api/v1/students?${params.toString()}`);
        if (alive) setListing(data);
      } catch (err) {
        if (!alive) return;
        if (err instanceof ApiUnauthorizedError) {
          setPhase("unauth");
        } else {
          setListError(asErrorMessage(err));
        }
      } finally {
        if (alive) setListLoading(false);
      }
    })();
    return () => { alive = false; };
  }, [phase, appliedQuery, page, reloadKey]);

  function submitSearch(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPage(1);
    setAppliedQuery(queryInput.trim());
  }

  function reload() {
    setReloadKey((key) => key + 1);
  }

  const nextPath = encodeURIComponent(window.location.pathname + "#api");

  return (
    <div className="page live-page">
      <PageHead
        title="Canlı API"
        subtitle="Bu səhifə demo yaddaşından deyil, Flask + PostgreSQL-dən oxuyur — /api/v1 endpoint-ləri."
        actions={<button className="btn ghost" type="button" onClick={reload}><RefreshCw size={16} /> Yenilə</button>}
      />
      <div className="live-source">
        <span className="live-pulse" />
        <strong>Read-only JSON API</strong>
        <span>same-origin sessiya · /api/v1</span>
      </div>

      {phase === "loading" && (
        <section className="panel live-state">
          <span className="live-state-icon"><Database size={24} /></span>
          <h2>Canlı API yoxlanılır…</h2>
          <p>/api/v1/me və /api/v1/stats sorğuları göndərilir.</p>
        </section>
      )}

      {phase === "unauth" && (
        <section className="panel live-state live-locked">
          <span className="live-state-icon"><ShieldCheck size={25} /></span>
          <p className="eyebrow">HTTP 401 · JSON</p>
          <h2>Canlı API giriş tələb edir</h2>
          <p>Əvvəlcə Flask tətbiqinə admin və ya müəllim hesabı ilə daxil olun. Girişdən sonra sizi yenidən bu səhifəyə qaytaracağıq.</p>
          <a className="btn primary" href={`/login?next=${nextPath}`}><LogIn size={16} /> Giriş səhifəsinə keç</a>
          <small>Demo datanın işləməsi üçün giriş lazım deyil; real məlumat isə sessiya tələb edir.</small>
        </section>
      )}

      {phase === "error" && (
        <section className="panel live-state live-locked">
          <span className="live-state-icon error"><AlertTriangle size={24} /></span>
          <p className="eyebrow">Bağlantı xətası</p>
          <h2>API cavabı alınmadı</h2>
          <p>{error}</p>
          <button className="btn primary" type="button" onClick={reload}><RefreshCw size={16} /> Yenidən yoxla</button>
          <small>Bu səhifəni Flask ünvanı ilə açın: <code>/static/demo-app/index.html#api</code>. Vite dev server (5173) yalnız UI-ı verir, API yoxdur.</small>
        </section>
      )}

      {phase === "ok" && stats && user && (
        <>
          <section className="live-stat-grid" aria-label="Canlı göstəricilər">
            <article className="live-stat-card"><span>Şagirdlər</span><strong>{stats.students.toLocaleString("az-AZ")}</strong><small>aktiv · PostgreSQL</small></article>
            <article className="live-stat-card"><span>Müəllimlər</span><strong>{stats.teachers}</strong><small>aktiv</small></article>
            <article className="live-stat-card"><span>Siniflər</span><strong>{stats.classes}</strong><small>aktiv</small></article>
            <article className="live-stat-card"><span>Həftəlik dərs</span><strong>{stats.timetable.toLocaleString("az-AZ")}</strong><small>cədvəl yazısı</small></article>
            <article className="live-stat-card"><span>Valideynlər</span><strong>{stats.guardians.toLocaleString("az-AZ")}</strong><small>aktiv</small></article>
          </section>

          <div className="live-columns">
            <section className="panel live-list-panel">
              <div className="panel-head">
                <div>
                  <p className="eyebrow">/api/v1/students</p>
                  <h2>Real şagird siyahısı</h2>
                </div>
                <span className="live-result-count"><b>{listing?.total ?? "…"}</b> nəticə</span>
              </div>
              <form className="live-search-form" onSubmit={submitSearch}>
                <label className="search-field">
                  <Search size={17} />
                  <span className="sr-only">Real şagird axtarışı</span>
                  <input value={queryInput} onChange={(e) => setQueryInput(e.target.value)} placeholder="Ad, soyad və ya ŞV nömrəsi…" />
                </label>
                <button className="btn primary" type="submit">Axtar</button>
                {appliedQuery && <button className="btn ghost" type="button" onClick={() => { setQueryInput(""); setAppliedQuery(""); setPage(1); }}>Təmizlə</button>}
              </form>

              {listError && <p className="form-error">{listError}</p>}
              <div className="table-wrap">
                <table className="data-table live-table">
                  <thead>
                    <tr><th>Şagird</th><th>Sinif</th><th>Status</th><th>ŞV nömrəsi</th><th>E-poçt</th></tr>
                  </thead>
                  <tbody>
                    {(listing?.items ?? []).map((s) => (
                      <tr key={s.id}>
                        <td><div className="person-cell"><Avatar name={`${s.first_name} ${s.last_name}`} size="sm" tone="mint" /><span><strong>{s.first_name} {s.last_name}</strong><small>ID {s.id}</small></span></div></td>
                        <td><span className="class-tag">{s.class_name ?? "—"}</span></td>
                        <td><span className={`status-chip ${s.status}`}><i />{STATUS_LABEL[s.status] ?? s.status}</span></td>
                        <td>{s.national_id ?? "—"}</td>
                        <td>{s.email ?? "—"}</td>
                      </tr>
                    ))}
                    {!listLoading && listing?.items.length === 0 && (
                      <tr><td colSpan={5}><div className="empty-state"><strong>Nəticə tapılmadı</strong><p>Başqa ad və ya ŞV nömrəsi ilə yoxlayın.</p></div></td></tr>
                    )}
                  </tbody>
                </table>
              </div>
              <footer className="table-foot">
                <span>{listLoading ? "Yüklənir…" : `${listing?.total ?? 0} nəticə · səhifə ${listing?.page ?? 1} / ${listing?.pages ?? 1}`}</span>
                <div className="pager">
                  <button className="icon-btn small" type="button" onClick={() => setPage((p) => Math.max(1, p - 1))} disabled={page <= 1}>Əvvəlki</button>
                  <button className="icon-btn small" type="button" onClick={() => setPage((p) => p + 1)} disabled={(listing?.pages ?? 1) <= page}>Sonrakı</button>
                </div>
              </footer>
            </section>

            <aside className="stack">
              <section className="panel live-user-panel">
                <p className="eyebrow">Sessiya</p>
                <div className="live-user-row">
                  <Avatar name={user.full_name} size="md" tone="mint" />
                  <div><strong>{user.full_name}</strong><small>{user.username} · {user.role_code}</small></div>
                </div>
                <p className="panel-help">Bu məlumat <code>/api/v1/me</code> endpoint-indən gəldi. Giriş sessiyası HttpOnly cookie ilə brauzerdə saxlanılır.</p>
              </section>
              <section className="panel live-endpoints">
                <div className="panel-head"><div><p className="eyebrow">API kataloqu</p><h2>Endpoint-lər</h2></div></div>
                <div className="api-list">
                  <div className="api-row"><span className="api-method">GET</span><code>/api/v1/me</code><CircleCheck size={14} /></div>
                  <div className="api-row"><span className="api-method">GET</span><code>/api/v1/stats</code><CircleCheck size={14} /></div>
                  <div className="api-row"><span className="api-method">GET</span><code>/api/v1/students</code><CircleCheck size={14} /></div>
                </div>
                <p className="panel-help"><ArrowUpRight size={13} /> Bu dərsdə yalnız oxuma (GET) var. Yazma endpoint-ləri üçün CSRF qoruması və validasiya lazımdır — növbəti addım.</p>
              </section>
              <a className="live-back" href="/login">Flask tətbiqinə qayıt <ArrowUpRight size={14} /></a>
            </aside>
          </div>
        </>
      )}
    </div>
  );
}
