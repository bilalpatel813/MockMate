import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import {
  FileCheck2,
  LayoutDashboard,
  LogOut,
  Mic,
  UserCircle2,
} from "lucide-react";
import { Logo } from "../common/Logo";
import { ThemeToggle } from "../common/ThemeToggle";
import { useAuth } from "../../hooks/useAuth";
import { errorMessage } from "../../features/authentication/authService";

const NAV_ITEMS = [
  { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { to: "/interview/setup", label: "Mock Interview", icon: Mic },
  { to: "/resume", label: "Resume Analyzer", icon: FileCheck2 },
  { to: "/profile", label: "Profile", icon: UserCircle2 },
];

export function DashboardSidebar() {
  const { pathname } = useLocation();
  const navigate = useNavigate();
  const { logout } = useAuth();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const handleLogout = async () => {
    setBusy(true);
    setError("");
    try {
      await logout();
      navigate("/");
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <aside className="w-full lg:w-64 shrink-0 rounded-2xl border border-violet-100 bg-white p-4 dark:border-white/10 dark:bg-[#120e26] flex flex-col justify-between gap-6">
      <div className="space-y-5">
        <div className="flex items-center justify-between">
          <Link to="/">
            <Logo />
          </Link>
          <ThemeToggle />
        </div>

        <nav className="space-y-1">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = pathname.startsWith(item.to);
            return (
              <Link
                key={item.to}
                to={item.to}
                className={`flex items-center gap-2.5 rounded-xl px-3.5 py-2.5 text-sm font-medium transition ${
                  active
                    ? "bg-gradient-to-r from-violet-600 to-indigo-600 text-white shadow-sm"
                    : "text-slate-700 hover:bg-violet-50 dark:text-slate-300 dark:hover:bg-white/5"
                }`}
              >
                <Icon className="h-4 w-4" />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>
      </div>

      <div><button
        type="button"
        onClick={handleLogout}
        disabled={busy}
        className="flex items-center gap-2.5 rounded-xl px-3.5 py-2.5 text-sm font-medium text-rose-600 hover:bg-rose-50 dark:text-rose-400 dark:hover:bg-rose-500/10"
      >
        <LogOut className="h-4 w-4" />
        <span>Logout</span>
      </button>{error && <p role="alert" className="text-xs text-rose-600">Logout failed: {error}</p>}</div>
    </aside>
  );
}
