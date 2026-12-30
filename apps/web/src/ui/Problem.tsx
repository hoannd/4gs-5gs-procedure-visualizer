import type { ReactNode } from "react";

import { useTranslation } from "./messages";

interface ProblemProps {
  title: string;
  children: ReactNode;
  canReload?: boolean;
  reloadLabel?: string;
}

export function Problem({
  title,
  children,
  canReload = false,
  reloadLabel,
}: ProblemProps) {
  const { messages } = useTranslation();
  return (
    <section className="problem" role="alert">
      <title>{`${title} · PSIM`}</title>
      <h1>{title}</h1>
      {children}
      {canReload && (
        <button
          type="button"
          onClick={() => {
            window.location.reload();
          }}
        >
          {reloadLabel ?? messages.reload}
        </button>
      )}
    </section>
  );
}
