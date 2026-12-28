import type { ReactNode } from "react";

import { useTranslation } from "./messages";

interface ProblemProps {
  title: string;
  children: ReactNode;
  canReload?: boolean;
}

export function Problem({ title, children, canReload = false }: ProblemProps) {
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
          {messages.reload}
        </button>
      )}
    </section>
  );
}
