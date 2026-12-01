import { Mail } from "lucide-react";
import { Logo } from "../common/Logo";

export function PublicFooter() {
  return (
    <footer className="border-t border-violet-100 bg-white/80 py-7 text-xs text-slate-600 dark:border-white/10 dark:bg-[#080614] dark:text-slate-400">
      <div className="mx-auto flex max-w-6xl flex-col sm:flex-row items-center justify-between gap-4 px-4">
        <Logo />

        <div className="flex flex-wrap items-center gap-5 font-medium">
          <a href="/#features" className="hover:text-violet-600 dark:hover:text-violet-400">
            Features
          </a>
          <a href="/#how-it-works" className="hover:text-violet-600 dark:hover:text-violet-400">
            How It Works
          </a>
          <a href="/#why-mockmate" className="hover:text-violet-600 dark:hover:text-violet-400">
            Why Us
          </a>
          <a href="/#faq" className="hover:text-violet-600 dark:hover:text-violet-400">
            FAQs
          </a>
        </div>

        <div className="inline-flex items-center gap-1.5">
          <Mail className="h-3.5 w-3.5 text-violet-500" />
          <span>hello@mockmate.dev</span>
        </div>
      </div>
    </footer>
  );
}