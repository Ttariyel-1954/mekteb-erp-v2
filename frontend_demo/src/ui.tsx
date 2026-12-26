import { useEffect, useId, type ReactNode } from "react";
import { createPortal } from "react-dom";
import { AlertTriangle, Check, CircleCheck, Info, X } from "lucide-react";
import type { ToastMessage } from "./types";

export function initials(name: string): string {
  return name
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((p) => p[0]?.toUpperCase() ?? "")
    .join("");
}

export function Avatar({ name, size = "md", tone = "mint" }: { name: string; size?: "sm" | "md" | "lg"; tone?: string }) {
  return (
    <span className={`avatar avatar-${size} avatar-${tone}`} aria-hidden="true">
      {initials(name)}
    </span>
  );
}

export function Modal({
  eyebrow,
  title,
  onClose,
  children,
  width = "md",
  footer,
}: {
  eyebrow?: string;
  title: string;
  onClose: () => void;
  children: ReactNode;
  width?: "sm" | "md" | "lg";
  footer?: ReactNode;
}) {
  const titleId = useId();
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") onClose();
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [onClose]);

  const node = (
    <div
      className="modal-backdrop"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) onClose();
      }}
    >
      <section className={`modal-card modal-${width}`} role="dialog" aria-modal="true" aria-labelledby={titleId}>
        <header className="modal-head">
          <div>
            {eyebrow && <p className="eyebrow">{eyebrow}</p>}
            <h2 id={titleId}>{title}</h2>
          </div>
          <button className="icon-btn modal-close" onClick={onClose} aria-label="Bağla" type="button">
            <X size={18} />
          </button>
        </header>
        <div className="modal-body">{children}</div>
        {footer && <footer className="modal-foot">{footer}</footer>}
      </section>
    </div>
  );
  return createPortal(node, document.body);
}

const toastIcon = {
  success: CircleCheck,
  info: Info,
  danger: AlertTriangle,
};

export function Toasts({ toasts, onDismiss }: { toasts: ToastMessage[]; onDismiss: (id: number) => void }) {
  return (
    <div className="toast-stack" aria-live="polite" aria-atomic="false">
      {toasts.map((toast) => {
        const Icon = toastIcon[toast.tone];
        return (
          <div className={`toast toast-${toast.tone}`} key={toast.id} role="status">
            <span className="toast-icon"><Icon size={17} /></span>
            <div className="toast-copy">
              <strong>{toast.title}</strong>
              {toast.detail && <span>{toast.detail}</span>}
            </div>
            <button className="toast-x" type="button" onClick={() => onDismiss(toast.id)} aria-label="Bildirişi bağla">
              <X size={14} />
            </button>
          </div>
        );
      })}
    </div>
  );
}

export function PageHead({
  title,
  subtitle,
  actions,
}: {
  title: string;
  subtitle: string;
  actions?: ReactNode;
}) {
  return (
    <header className="page-head">
      <div>
        <p className="eyebrow">Məktəb ERP · idarəetmə</p>
        <h1>{title}</h1>
        <p>{subtitle}</p>
      </div>
      {actions && <div className="page-head-actions">{actions}</div>}
    </header>
  );
}

export function EmptyState({ title, text }: { title: string; text: string }) {
  return (
    <div className="empty-state">
      <span className="empty-icon"><Check size={22} /></span>
      <strong>{title}</strong>
      <p>{text}</p>
    </div>
  );
}
