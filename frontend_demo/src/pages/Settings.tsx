import { ArrowUpRight, Database, Moon, RotateCcw, Sparkles, Sun } from "lucide-react";
import { PageHead } from "../ui";

export default function Settings({
  theme,
  onTheme,
  onReset,
}: {
  theme: "light" | "dark";
  onTheme: (theme: "light" | "dark") => void;
  onReset: () => void;
}) {
  return (
    <div className="page">
      <PageHead title="Parametrlər" subtitle="Görünüş, demo məlumatı və bu interfeysin texnologiyaları." />
      <div className="settings-grid">
        <section className="panel">
          <div className="panel-head"><div><p className="eyebrow">Görünüş</p><h2>Tema</h2></div></div>
          <p className="panel-help">İşıqlı və qaranlıq tema arasında seçim edin. Seçim brauzerin yaddaşında saxlanılır.</p>
          <div className="theme-switch" role="group" aria-label="Tema seçimi">
            <button className={`theme-option ${theme === "light" ? "active" : ""}`} type="button" onClick={() => onTheme("light")}><Sun size={18} /><span><b>İşıqlı</b><small>Səhər işığı</small></span></button>
            <button className={`theme-option ${theme === "dark" ? "active" : ""}`} type="button" onClick={() => onTheme("dark")}><Moon size={18} /><span><b>Qaranlıq</b><small>Axşam rejimi</small></span></button>
          </div>
        </section>
        <section className="panel">
          <div className="panel-head"><div><p className="eyebrow">Demo</p><h2>Məlumat</h2></div><Database size={18} className="muted-icon" /></div>
          <p className="panel-help">Bütün dəyişikliklər yalnız bu brauzerin <code>localStorage</code>-ında saxlanılır. Real məlumat bazasına toxunulmur.</p>
          <button className="btn danger" type="button" onClick={onReset}><RotateCcw size={16} /> Demo məlumatını sıfırla</button>
        </section>
        <section className="panel settings-stack">
          <div className="panel-head"><div><p className="eyebrow">Texnologiya</p><h2>Bu interfeys nə ilə qurulub?</h2></div></div>
          <div className="tech-chips">
            <span>React 19</span><span>Vite 8</span><span>TypeScript 7</span><span>lucide-react</span><span>CSS variables</span><span>localStorage</span>
          </div>
          <p className="panel-help"><Sparkles size={14} /> Komponentlər bir-birindən ayrıdır: səhifə, modal, filtr, toast. Yeni xüsusiyyət əlavə etmək üçün yalnız uyğun komponenti dəyişmək lazımdır.</p>
          <a className="text-link" href="/login">Flask tətbiqinə qayıt <ArrowUpRight size={14} /></a>
        </section>
      </div>
    </div>
  );
}
