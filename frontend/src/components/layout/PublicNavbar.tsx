import { Link, useNavigate } from "react-router-dom";
import { ArrowRight, LogIn } from "lucide-react";
import { Logo } from "../common/Logo";
import { ThemeToggle } from "../common/ThemeToggle";
import { Button } from "../ui/Button";
import { useAuth } from "../../hooks/useAuth";

export function PublicNavbar() {
  const navigate = useNavigate();
  const { isAuthenticated } = useAuth();

  return (
    <header className="sticky top-0 z-30 border-b border-violet-100 bg-white/85 backdrop-blur-md dark:border-white/10 dark:bg-[#080614]/85">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3.5">
        <Link to="/">
          <Logo />
        </Link>

        <nav className="hidden md:flex items-center gap-7 text-sm font-medium text-slate-600 dark:text-slate-300">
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
        </nav>

        <div className="flex items-center gap-2.5">
          <ThemeToggle />

          {isAuthenticated ? (
            <Button
              variant="outline"
              className="px-3.5 py-2 text-xs sm:text-sm"
              onClick={() => navigate("/dashboard")}
            >
              Dashboard
            </Button>
          ) : (
            <Button
              variant="outline"
              className="px-3.5 py-2 text-xs sm:text-sm"
              onClick={() => navigate("/login")}
            >
              <LogIn className="h-4 w-4" />
              Login
            </Button>
          )}

          <Button
            className="px-4 py-2 text-xs sm:text-sm rounded-full"
            onClick={() => navigate("/interview/setup")}
          >
            Start Interview
            <ArrowRight className="h-4 w-4" />
          </Button>
        </div>
      </div>
    </header>
  );
}