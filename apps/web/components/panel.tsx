import type { ReactNode } from "react";

export function Panel({
  title,
  kicker,
  children,
  className
}: {
  title: string;
  kicker?: string;
  children: ReactNode;
  className?: string;
}) {
  return (
    <section className={className ? `panel ${className}` : "panel"}>
      <header className="panel__header">
        {kicker ? <p className="panel__kicker">{kicker}</p> : null}
        <h2>{title}</h2>
      </header>
      {children}
    </section>
  );
}
