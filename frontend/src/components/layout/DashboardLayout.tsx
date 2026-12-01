import type { ReactNode } from "react";
import { DashboardSidebar } from "./DashboardSidebar";
import { PublicFooter } from "./PublicFooter";

export function DashboardLayout({ children }: { children: ReactNode }) {
  return (
    <div className="min-h-screen bg-[#f6f5ff] text-slate-900 dark:bg-[#080614] dark:text-white flex flex-col">
      <div className="mx-auto w-full max-w-6xl flex-1 px-4 py-6">
        <div className="flex flex-col lg:flex-row gap-6 items-start">
          <DashboardSidebar />
          <main className="w-full flex-1 min-w-0 space-y-6">{children}</main>
        </div>
      </div>
      <PublicFooter />
    </div>
  );
}