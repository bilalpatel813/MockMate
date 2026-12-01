import type { ButtonHTMLAttributes, ReactNode } from "react";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "outline" | "ghost";
  children: ReactNode;
}

export function Button({
  variant = "primary",
  className = "",
  children,
  ...rest
}: ButtonProps) {
  const base =
    "inline-flex items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-sm font-semibold transition disabled:opacity-50 cursor-pointer";

  const styles: Record<string, string> = {
    primary:
      "bg-gradient-to-r from-violet-600 to-indigo-600 text-white shadow-md shadow-violet-600/25 hover:opacity-95",
    secondary:
      "bg-violet-100 text-violet-900 hover:bg-violet-200 dark:bg-violet-950/80 dark:text-violet-200 dark:hover:bg-violet-900/80",
    outline:
      "border border-violet-200 bg-white text-slate-800 hover:bg-violet-50 dark:border-white/15 dark:bg-white/5 dark:text-white dark:hover:bg-white/10",
    ghost:
      "text-slate-700 hover:bg-violet-100/70 dark:text-slate-300 dark:hover:bg-white/10",
  };

  return (
    <button className={`${base} ${styles[variant]} ${className}`} {...rest}>
      {children}
    </button>
  );
}