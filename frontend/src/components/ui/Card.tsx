import type { ReactNode } from "react";

export function Card({
  children,
  className = "",
}: {
  children: ReactNode;
  className?: string;
}) {
  return (
    <div
      className={`rounded-2xl border border-violet-100 bg-white p-5 shadow-sm dark:border-white/10 dark:bg-[#120e26] ${className}`}
    >
      {children}
    </div>
  );
}